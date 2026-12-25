# 个人技能仓库讨论记录

记录日期为 2026 年 12 月 25 日。本文记录收录范围和待讨论事项，供后续接着更新。

## 仓库定位

把日常工作中积累的个人方法整理成可复用的技能，保存到 GitHub。技能面向 Codex、Claude Code、Z Code 以及使用 DeepSeek 等模型的 Agent 工具。

收录范围包括两类：

- **自研技能**。个人形成的流程、判断规则、模板和验收方法，包括可以从项目实践中提炼出来的通用经验。
- **高价值第三方技能**。对个人工作有明确价值、值得在仓库留存的技能，保留上游来源和本地改动信息。高频更新且可以直接安装的技能包，以及通用开发工具，继续从原渠道维护和安装。

仓库首页按工作用途分组，另行标注来源。来源尚未确认的技能保留待核对状态，已选状态仅代表同意纳入整理范围。

## 已选清单

共 10 项。下表第一列按工作用途分类，技能名沿用当前本机名称。

| 分类 | 当前技能名 | 收录要点 |
| --- | --- | --- |
| 前端与界面 | `office-web-ui-system` | 办公后台、管理系统和数据页面的界面设计、实现与验收。Codex 和 Z Code 版已有少量差异，可对照整理。 |
| 前端与界面 | `modern-web-guidance` | 浏览器兼容性、Baseline 特性和渐进增强。第三方来源为 `GoogleChrome/modern-web-guidance`。 |
| 前端与界面 | `make-interfaces-feel-better` | 界面细节、动效和交互审查。第三方来源为 `jakubkrehel/make-interfaces-feel-better`，本机不同版本的差异待核对。 |
| 开发协作 | `hoyo-worktree-init` | 新项目的 Git worktree 初始化、关联仓库和项目级工作流。归档名建议为 `git-worktree-init`。 |
| 需求与文档 | `my-requirement-design` | 调研后从纸质表单照片、Excel 等原始资料出发，通过对话澄清需求并形成设计。重点保留滚动需求映射、确认笔记、来源字段追溯和公式抽样试算。 |
| 需求与文档 | `axure-rp-html-ingest` | 读取 Axure RP 的 HTML 导出包，提取页面、交互和需求素材。 |
| 需求与文档 | `axure-requirements-doc-writer` | 根据原型素材和已确认的需求口径编写需求文档，与导入技能配合使用。 |
| 需求与文档 | `hoyo-write-system-user-manual` | 按真实菜单和操作路径取证，先交付带截图的 Word 样章，再按确认的写法扩写。归档名建议为 `write-system-user-manual`。 |
| 视觉与生图 | `using-codex-imagegen` | 保存需求理解、生图、结果确认和交付的工作方法，Codex 的调用与结果提取作为客户端适配。通用技能名建议为 `image-generation-workflow`。 |
| 视觉与生图 | `gpt-image-2-style-library` | GPT Image 风格选择和提示词工作流。记录模板来源 `freestylefly/awesome-gpt-image-2`，安装说明按客户端适配。 |

`my-requirement-design` 已确认收录。简单场景可以直接对话，技能的价值主要体现在资料多、需要分轮确认、设计口径要可追溯的项目中。

## 独立使用的技能

- **Matt Pocock 技能组**。对日常工作有价值，上游更新频繁，直接安装和更新原技能包。
- **Playwright CLI、浏览器调试和 MySQL 等通用开发工具技能**。按各开发环境需要独立安装。
- **`video-to-document`**。由本地提交 `99d2649` 加入 AstrBot 视频插件，负责理解视频、按正文要点选取原片画面、复核时间点和截图，再制作图文文档。它依赖机器人侧的视频理解、取帧和文档工具，保留在 AstrBot 插件中。

## 跨 Agent 适配与命名

- 每项技能以一份 `SKILL.md` 为正文，说明输入、流程、产物和验收方式，用相对路径关联脚本、模板及参考资料。
- 将各客户端的技能发现位置、安装方式和专用工具调用写在适配说明中。具备相应工具的客户端再启用相关步骤，实际兼容性按客户端验证。
- 公司项目中使用的 `hoyo-` 前缀适合内部识别。归档时使用 `git-worktree-init`、`write-system-user-manual` 和 `image-generation-workflow`，本机原标题保留在清单中便于检索。
- Z Code 已有部分技能副本。`using-codex-imagegen` 在 Z Code 下仍链接到 Codex 版，其工具步骤需要单独适配。

## 仓库分组

首页使用「界面与视觉」「需求与文档」「开发协作」三组。技能目录统一为 `skills/<技能名>/`，按技能名称直接进入正文。来源作为首页表格的一列，第三方技能附上游链接和许可文件。

## 后续讨论

- 盘点已覆盖 Codex、Agents、Claude 和 Z Code 的全局目录，按目录名去重共 121 项。项目内技能仅做过抽查，`session-handoff` 和 `markdown-pdf-cn` 等仍是待讨论候选。
- 继续核对来源尚未确认的本机技能，以及各个 Agent 的安装入口和实际运行表现。
