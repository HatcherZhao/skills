#!/usr/bin/env python3
"""从 Codex rollout JSONL 中恢复内置生图返回的图片。"""

from __future__ import annotations

import argparse
import base64
import binascii
import json
import struct
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RecoveredImage:
    """描述一个可恢复的内置生图结果。"""

    call_id: str
    status: str
    data: bytes
    extension: str
    width: int | None
    height: int | None


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""

    parser = argparse.ArgumentParser(
        description="从 Codex rollout 会话记录中提取未显示的内置生图结果。"
    )
    parser.add_argument(
        "--session-log",
        type=Path,
        help="指定 rollout JSONL；省略时自动查找最近包含图片结果的会话。",
    )
    parser.add_argument(
        "--sessions-root",
        type=Path,
        default=Path.home() / ".codex" / "sessions",
        help="自动发现会话时使用的根目录。",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path.cwd() / "output" / "imagegen",
        help="恢复图片的输出目录。",
    )
    parser.add_argument(
        "--prefix",
        default="recovered-imagegen",
        help="输出文件名前缀。",
    )
    return parser.parse_args()


def decode_result(result: str) -> bytes:
    """解码原始 Base64 或 data URL 图片结果。"""

    encoded = result.split(",", 1)[1] if result.startswith("data:") else result
    try:
        return base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as error:
        raise ValueError("result 不是有效的 Base64 图片数据") from error


def detect_image(data: bytes) -> tuple[str, int | None, int | None]:
    """识别常见图片格式并读取基础尺寸。"""

    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        width, height = struct.unpack(">II", data[16:24])
        return "png", width, height
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg", *read_jpeg_size(data)
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "webp", None, None
    raise ValueError("result 解码成功，但不是受支持的 PNG、JPEG 或 WebP 图片")


def read_jpeg_size(data: bytes) -> tuple[int | None, int | None]:
    """读取 JPEG SOF 段中的宽高。"""

    index = 2
    while index + 9 < len(data):
        if data[index] != 0xFF:
            index += 1
            continue
        marker = data[index + 1]
        index += 2
        if marker in {0xD8, 0xD9}:
            continue
        if index + 2 > len(data):
            break
        segment_length = struct.unpack(">H", data[index : index + 2])[0]
        if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
            if index + 7 <= len(data):
                height, width = struct.unpack(">HH", data[index + 3 : index + 7])
                return width, height
            break
        if segment_length < 2:
            break
        index += segment_length
    return None, None


def recoverable_images(session_log: Path) -> list[RecoveredImage]:
    """读取会话并返回其中所有有效的内置生图结果。"""

    images: list[RecoveredImage] = []
    with session_log.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                print(f"警告：跳过无法解析的第 {line_number} 行", file=sys.stderr)
                continue

            payload = event.get("payload")
            if not isinstance(payload, dict) or payload.get("type") != "image_generation_call":
                continue
            result = payload.get("result")
            if not isinstance(result, str) or not result.strip():
                continue

            try:
                data = decode_result(result)
                extension, width, height = detect_image(data)
            except ValueError as error:
                print(
                    f"警告：跳过 {payload.get('id', 'unknown')}：{error}",
                    file=sys.stderr,
                )
                continue

            images.append(
                RecoveredImage(
                    call_id=str(payload.get("id") or "unknown"),
                    status=str(payload.get("status") or "unknown"),
                    data=data,
                    extension=extension,
                    width=width,
                    height=height,
                )
            )
    return images


def discover_session(sessions_root: Path) -> tuple[Path, list[RecoveredImage]]:
    """选择最近修改且包含有效图片结果的 rollout 会话。"""

    candidates = sorted(
        sessions_root.rglob("rollout-*.jsonl"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    for candidate in candidates:
        images = recoverable_images(candidate)
        if images:
            return candidate, images
    raise FileNotFoundError(f"在 {sessions_root} 下没有找到可恢复的内置生图结果")


def available_path(out_dir: Path, prefix: str, index: int, extension: str) -> Path:
    """生成不会覆盖已有文件的输出路径。"""

    base = out_dir / f"{prefix}-{index}.{extension}"
    if not base.exists():
        return base
    suffix = 2
    while True:
        candidate = out_dir / f"{prefix}-{index}-v{suffix}.{extension}"
        if not candidate.exists():
            return candidate
        suffix += 1


def main() -> int:
    """执行恢复流程并输出可核验结果。"""

    args = parse_args()
    if args.session_log:
        session_log = args.session_log.expanduser().resolve()
        if not session_log.is_file():
            print(f"错误：会话文件不存在：{session_log}", file=sys.stderr)
            return 2
        images = recoverable_images(session_log)
    else:
        try:
            session_log, images = discover_session(args.sessions_root.expanduser().resolve())
        except FileNotFoundError as error:
            print(f"错误：{error}", file=sys.stderr)
            return 2

    if not images:
        print(
            f"错误：{session_log} 中没有包含有效 result 的 image_generation_call",
            file=sys.stderr,
        )
        return 2

    out_dir = args.out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"会话：{session_log}")

    for index, recovered in enumerate(images, start=1):
        output = available_path(out_dir, args.prefix, index, recovered.extension)
        output.write_bytes(recovered.data)
        dimensions = (
            f"{recovered.width}x{recovered.height}"
            if recovered.width and recovered.height
            else "尺寸未知"
        )
        mismatch = (
            f"；状态仍为 {recovered.status}，但 result 已包含有效图片"
            if recovered.status != "completed"
            else ""
        )
        print(
            f"已恢复：{output}（{dimensions}，{len(recovered.data)} 字节，"
            f"调用 {recovered.call_id}{mismatch}）"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
