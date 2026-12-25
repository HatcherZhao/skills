# 个人技能库

收录日常工作中形成的可复用方法，以及值得保留的第三方技能。首页按**用途场景**分三组，表中单独标注来源。每项技能都直接放在 `skills/<技能名>/`，点名称即可查看 `SKILL.md`。

## 界面与视觉

| 技能 | 用途 | 来源 |
| --- | --- | --- |
| [office-web-ui-system](skills/office-web-ui-system/SKILL.md) | 设计、实现和验收办公后台、管理系统及数据页面 | 本机工作流，有个人项目维护记录 |
| [modern-web-guidance](skills/modern-web-guidance/SKILL.md) | 查浏览器兼容性、Baseline 特性和渐进增强方案 | 第三方 [GoogleChrome](https://github.com/GoogleChrome/modern-web-guidance)，[Apache-2.0](skills/modern-web-guidance/LICENSE) |
| [make-interfaces-feel-better](skills/make-interfaces-feel-better/SKILL.md) | 审查界面细节、动效、排版和交互反馈 | 第三方 [Jakub Krehel](https://github.com/jakubkrehel/make-interfaces-feel-better)，[MIT](skills/make-interfaces-feel-better/LICENSE) |
| [image-generation-workflow](skills/image-generation-workflow/SKILL.md) | 从需求和参考图出发，生成、验证并交付项目图片 | 本机工作流，原名 `using-codex-imagegen` |
| [gpt-image-2-style-library](skills/gpt-image-2-style-library/SKILL.md) | 选择 GPT Image 风格并编写可复用的出图提示词 | 本机整理，模板源于 [awesome-gpt-image-2](https://github.com/freestylefly/awesome-gpt-image-2)，[MIT](skills/gpt-image-2-style-library/LICENSE) |

## 需求与文档

| 技能 | 用途 | 来源 |
| --- | --- | --- |
| [my-requirement-design](skills/my-requirement-design/SKILL.md) | 用原始调研资料澄清需求，持续维护需求映射和设计文档 | 个人工作方法 |
| [axure-rp-html-ingest](skills/axure-rp-html-ingest/SKILL.md) | 将 Axure RP HTML 导出包提取为站点图及页面级 JSON、Markdown | 本机工作流，附导入脚本 |
| [axure-requirements-doc-writer](skills/axure-requirements-doc-writer/SKILL.md) | 根据 Axure 原型及已确认口径编写需求文档 | 本机工作流，与导入技能配套 |
| [write-system-user-manual](skills/write-system-user-manual/SKILL.md) | 根据真实菜单和操作截图编写用户手册，先交付 Word 样章 | 本机工作流，原名 `hoyo-write-system-user-manual` |

## 开发协作

| 技能 | 用途 | 来源 |
| --- | --- | --- |
| [git-worktree-init](skills/git-worktree-init/SKILL.md) | 初始化 Git worktree 工作流，支持多个关联仓库 | 本机工作流，有个人项目维护记录，原名 `hoyo-worktree-init` |

## 使用方式

将所需的 `skills/<技能名>/` 整个目录放入所用 Agent 的技能目录，或让 Agent 直接阅读其中的 `SKILL.md`。脚本、模板和资料使用相对路径。Worktree 和生图的 Codex 专用步骤各有配套说明，其他客户端使用自身提供的工具。

本机工作流的来源标注说明归档副本的来历。只有已确认的个人经验归为个人工作方法，第三方内容沿用各自的上游许可。

[收录讨论记录](docs/skill-repository-discussion.md)
