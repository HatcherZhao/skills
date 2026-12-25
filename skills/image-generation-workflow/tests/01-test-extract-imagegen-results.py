"""验证 Codex 内置生图结果恢复脚本。"""

from __future__ import annotations

import base64
import json
import struct
import subprocess
import tempfile
import unittest
import zlib
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = SKILL_ROOT / "scripts" / "01-extract-imagegen-results.py"


def build_png(width: int = 2, height: int = 1) -> bytes:
    """构造无需第三方依赖的最小 RGB PNG。"""

    def chunk(kind: bytes, payload: bytes) -> bytes:
        checksum = zlib.crc32(kind + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", checksum)

    signature = b"\x89PNG\r\n\x1a\n"
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    pixels = b"\x00" + b"\x10\x20\x30" * width
    return signature + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b"")


class ExtractImagegenResultsTest(unittest.TestCase):
    """覆盖状态未完成但图片数据已返回的真实故障形态。"""

    def test_extracts_png_even_when_status_is_generating(self) -> None:
        """只要 result 有有效图片，不能因 generating 状态放弃恢复。"""

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            session_log = root / "rollout.jsonl"
            output_dir = root / "output"
            png = build_png()
            event = {
                "timestamp": "2026-07-31T10:45:39.791Z",
                "type": "response_item",
                "payload": {
                    "type": "image_generation_call",
                    "id": "ig_test123",
                    "status": "generating",
                    "result": base64.b64encode(png).decode("ascii"),
                    "revised_prompt": "测试图片",
                },
            }
            session_log.write_text(json.dumps(event) + "\n", encoding="utf-8")

            completed = subprocess.run(
                [
                    "python3",
                    str(SCRIPT_PATH),
                    "--session-log",
                    str(session_log),
                    "--out-dir",
                    str(output_dir),
                ],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(completed.returncode, 0, completed.stderr)
            files = list(output_dir.glob("*.png"))
            self.assertEqual(len(files), 1, completed.stdout)
            self.assertEqual(files[0].read_bytes(), png)
            self.assertIn("2x1", completed.stdout)
            self.assertIn("状态仍为 generating", completed.stdout)


if __name__ == "__main__":
    unittest.main()
