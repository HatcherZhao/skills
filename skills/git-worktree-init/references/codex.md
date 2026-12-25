# Codex Worktree 工作流

为当前项目生成或修复本机使用的 `worktree-dev`、`worktree-update`、`worktree-push`、`worktree-clean`。这四个项目级技能仍使用原名。

## 硬性前置条件

生成任何文件前，必须取得用户对关联项目和分支规则的明确确认。不要通过目录扫描、仓库名称或历史记录推断关联关系并直接创建技能。

新项目或不存在可读取旧配置的项目，第一轮只问一个问题：

> 请列出当前项目的所有关联项目；每项请写明“本地路径 | 端类型（后端/前端/运维/数据/其他）| 是否与本项目成组创建和发布 worktree”。

收到用户回答后，逐项验证路径为 Git 仓库。仅可将验证结果用于确认，不可私自补充关联项目。

### 旧项目迁移快捷确认

当目标项目已经存在 `.codex/worktree-suite/01-project-settings.sh` 时，不要求用户手工重述整组关联关系。目标项目根目录解析完成后，可对该文件做**只读、非执行**解析，提取已有的 `REPO_PATHS`、`REPO_TYPES`、`REMOTE_NAME`、`BASE_BRANCH`、`PUBLISH_STAGES`、`FEATURE_PREFIX`、`WORKTREE_ROOT`、`MAX_WORKTREE_GROUPS`、端口规则与发布保护项。

1. 禁止 `source`、`eval` 或执行旧设置文件；它只是可供复用的候选配置，不是可信脚本。
2. 逐项验证已记录的仓库路径仍是 Git 仓库；可读取候选 remote 和分支，但不得借此补充新关联项目。
3. 将旧配置、缺失字段和将覆盖的本机文件一次性展示给用户，并只问一个确认问题：

   > 检测到既有 worktree 配置。请回复“确认现有配置并升级”，或只列出需要修改的字段。

4. 用户回复“确认现有配置并升级”才视为同时确认已展示的关联项目、端类型、基线、发布链路和其他参数；不得静默复用旧配置。
5. 若旧配置缺少发布链路、存在无法安全解析的值、任一记录路径不再是 Git 仓库，或用户要求变更关联范围，改为只追问缺失/异常字段；仅在配置完全不可用时才回退到“请列出所有关联项目”的新项目问题。

这条快捷路径仅减少重复录入，不降低再次确认要求，也绝不扩大旧项目的关联范围。

在生成前还必须确认每个关联仓库的：

- `remote` 名称与功能分支基线分支。
- 发布链路，例如 `dev -> release`、`develop -> test -> main`，或仅合并回 `main`。
- 功能分支前缀、worktree 根目录、是否要求所有关联仓库成组存在。
- 发布后的保护检查，例如 release 专属文件；没有则明确记录为“无”。
- 可选的本地联调端口槽位与运行覆盖参数。

分支可在用户指定关联项目后由 Git 读取候选项，但必须将读取结果展示给用户确认。发布链路不明确时，不生成 `worktree-push`。

## 生成规则

### 目标项目根目录解析（必须先执行）

不要将当前进程目录直接视为目标项目目录。Codex、IDE 和 Git worktree 常在临时 linked worktree 中运行；项目级技能必须写入用户实际使用的主 worktree。

1. 运行 `git rev-parse --git-common-dir`。
2. 若结果指向非 bare 仓库的 `<主工作区>/.git`，将其父目录作为候选目标；用 `git worktree list --porcelain` 确认该目录是登记的 worktree。
3. 否则才使用 `git rev-parse --show-toplevel`。
4. 在任何差异检查、删除、生成或本机忽略操作前，向用户展示解析出的绝对目标路径；临时路径（例如包含 `/.codex/worktrees/`）不得作为默认写入目标。
5. 只有用户明确要求在某个 linked worktree 单独安装时，才允许写入该 linked worktree。

后续所有“目标项目”“项目根目录”和 `.git/info/exclude` 均指上述解析结果，而不是调用命令所在目录。

在用户确认映射和分支规则后，生成以下本机文件：

```text
<项目根目录>/.codex/
  worktree-suite/01-project-settings.sh
  skills/worktree-dev/agents/openai.yaml
  skills/worktree-update/
  skills/worktree-push/
  skills/worktree-clean/
<项目根目录>/.agents/
  skills -> <项目根目录>/.codex/skills
```

`01-project-settings.sh` 是四个技能共用的内部参数文件，不是可调用技能；其中保存已经确认的项目路径、端类型、分支链路、发布保护项和端口规则。不要把项目设置重复写入四份脚本。

生成的脚本必须是项目自包含的：不得依赖本全局技能文件在未来仍存在，也不得写死特定项目的路径、分支、端口或发布保护文件。

`git-worktree-init` 是全局初始化器；`worktree-*` 始终是当前项目的本机私有技能。不得把 `worktree-*` 写入 `~/.codex/skills` 或其他全局目录。Codex 的仓库技能发现入口是 `.agents/skills`，因此项目主工作区必须创建 `.agents/skills -> .codex/skills` 的软链接；`.codex/skills` 继续作为项目内的唯一技能源目录，绝不复制四个技能文件。

`worktree-dev` 是创建新业务组的显式操作，不是“开始开发”的同义词。用户通常仅提供功能组名称；此时只创建对应 worktree 组、绑定当前 Codex 会话并结束，不得自行分析需求、修改代码、启动服务或开始开发。生成其 `agents/openai.yaml`，设置 `policy.allow_implicit_invocation: false`；只有用户明确调用 `$worktree-dev` 或明确要求创建一个新的功能 worktree 组时才能使用。普通的开发、修复、测试、提交、继续当前任务或“在这个 worktree 中工作”都必须继续当前会话已绑定的功能组；无绑定时才继续当前目录，绝不调用 `worktree-dev`。

### 会话 worktree 绑定

生成项目级技能时，必须额外生成：

```text
<项目根目录>/.codex/
  worktree-suite/02-session-worktree-context.sh
  worktree-suite/03-feature-display-name.sh
  worktree-suite/sessions/<CODEX_THREAD_ID>.env
  skills/worktree-dev/scripts/03-session-worktree-context.sh
  skills/worktree-dev/scripts/04-feature-display-name.sh
```

`02-session-worktree-context.sh` 是供四个项目技能共享的本机 helper。`worktree-dev` 在每个关联仓库的 linked worktree 全部创建成功后，使用 `CODEX_THREAD_ID`（可回退 `CODEX_SESSION_ID`）将当前会话绑定到唯一 feature key；`--dry-run` 不得写入绑定。若当前会话已有有效绑定，`worktree-dev` 必须从项目基准 checkout 和业务 worktree 两种调用位置一律拒绝创建第二组，提示继续当前绑定组。绑定文件只能记录经严格校验的 feature key，且必须在 `.codex/` 本机忽略范围内。

必须提供 `03-session-worktree-context.sh`，支持 `--status`、`--attach --feature-key <key>` 和 `--clear`：前者显示绑定 feature key 及全部关联仓库的绝对 worktree 路径；`--attach` 只绑定一组已完整存在的 worktree；`--clear` 只删除当前会话的本机绑定，不删除 worktree 或分支。

Codex Desktop 任务的工作目录不能由 shell 脚本改变。创建或 attach 成功后，技能必须明确输出后端、前端等每个关联仓库的绝对 worktree 路径，并要求当前会话后续代码编辑、测试、Git 命令和服务启动显式使用这些路径。`worktree-update`、`worktree-push` 在未传 `--feature-key` 且调用目录不是业务 worktree 时，必须回退解析当前会话绑定；`worktree-clean` 成功删除当前会话绑定组后必须自动清除该绑定，且组回收时必须清理**所有**指向被删组的会话绑定文件，防止幽灵绑定残留（详见「四个项目级技能的最低行为」中 `worktree-clean` 条目）。不得宣称已经切换了 Codex Desktop 任务自身的工作目录。

### 功能组中英文名称

必须生成 `03-feature-display-name.sh`，将 `feature key<TAB>中文功能名` 保存到项目根目录 `.codex/worktree-suite/feature-display-names.tsv`。`worktree-dev` 创建组时必须接收 `--display-name <中文功能名>` 并在创建成功后登记；当用户只提供中文业务名称时，先由调用方生成英文 feature key，再把原始或归纳后的中文业务名称传给 `--display-name`，不得只保存英文 slug。

`worktree-clean` 的每个仓库列表和最终业务组汇总必须同时输出 `Feature key（英文）` 与 `功能名称（中文）`，不得只列路径或英文 key。对于初始化前已经存在、尚未登记中文名的历史组，优先显示该组最近一条非合并提交摘要作为临时中文说明；同时提供 `worktree-dev/scripts/04-feature-display-name.sh --set --feature-key <key> --display-name <中文名>` 覆盖并持久化。该名称文件属于 `.codex/` 本机忽略数据，不进入 Git。

### Linked worktree 技能入口

项目级技能保持本机私有、由 `.git/info/exclude` 忽略时，`git worktree add` 不会复制它们。生成的 `worktree-dev` 脚本必须在每个关联仓库的 linked worktree 创建完成后：

1. 创建 `<linked-worktree>/.agents/`（如不存在）。
2. 创建 `<linked-worktree>/.agents/skills` 到项目主工作区 `.codex/skills` 的本机软链接；这是 Codex 实际扫描的项目级发现入口。
3. 为旧调用路径兼容，可同时创建 `<linked-worktree>/.codex/skills` 到同一技能源的软链接，但不得将其作为唯一发现入口。
4. 在 linked worktree 自己的 `git rev-parse --git-path info/exclude` 中确保同时存在 `.agents/` 和 `.codex/`；linked worktree 使用独立 Git 目录，不能只配置主工作区。
5. 绝不复制技能文件、绝不将链接加入 Git、绝不覆盖 linked worktree 已有的 `.agents/skills` 或 `.codex/skills`。

`worktree-dev` 的脚本还必须在创建前以 `git rev-parse --show-toplevel` 判断调用者是否位于已确认的 `WORKTREE_ROOT` 业务 worktree 中。若是，立即拒绝并明确提示“已在业务 worktree，继续当前工作；发布请使用 worktree-push”，即使传入了新的功能 key 或 `--dry-run` 也不得创建或规划新组。该脚本级校验是对技能元数据的兜底，不能只依赖模型是否正确选择技能。

同时生成一个可重复执行的 repair 脚本，用于给历史 linked worktree 补齐相同入口。这样从业务 worktree 新开 Codex 任务时也能发现 `worktree-dev`、`worktree-update`、`worktree-push` 和 `worktree-clean`。

若目标项目已有任一 `worktree-*` 技能、`.codex/worktree-suite/` 或 `.agents/skills`，先展示差异并询问是否覆盖；不得静默覆盖。

### 历史项目再次初始化与迁移

旧版初始化器创建的项目也可再次执行本初始化技能，以升级生成器并修复已经存在的 linked worktree。再次初始化不是“只创建新文件”：在用户确认覆盖既有本机技能后，必须完成以下迁移动作：

1. 保留并再次确认关联仓库、端类型、基线分支和发布链路；存在可读的 `01-project-settings.sh` 时，按“旧项目迁移快捷确认”展示并由用户一句确认复用，不得根据旧设置静默猜测或扩大关联范围。
2. 展示现有 `.codex/worktree-suite/`、`worktree-*` 技能与新模板的差异，以及将要覆盖的本机文件；用户明确确认后才覆盖。
3. 生成或更新带有 `.agents/skills` 发现入口与 `.codex/skills` 兼容入口逻辑的 `worktree-dev` 和历史 repair 脚本。
4. **立即实际执行** repair 脚本（不是只执行 `--dry-run`），先为项目主工作区补齐 `.agents/skills -> .codex/skills`，再为已登记的历史业务 linked worktree 补齐 `.agents/skills -> <主工作区>/.codex/skills`，并写入各自 Git 目录的 `.agents/`、`.codex/` 忽略规则。
5. repair 必须跳过主工作区、`.publish-*` 临时 worktree，以及已有但不指向预期目标的 `.agents/skills` 或 `.codex/skills`；对跳过项逐一报告原因，绝不删除、替换或覆盖用户已有的本机技能目录/链接。
6. 对每个成功修复的 linked worktree，验证 `.agents/skills` 软链接目标可读取 `worktree-push/SKILL.md`，并以该 worktree 自身的 Git 目录验证 `.agents/`、`.codex/` 均被本机忽略。

因此，针对旧项目的正确修复方式是“再次 init 并确认覆盖本机技能模板”，不是把 `.agents/` 或 `.codex/` 纳入版本控制，也不是手工复制四个技能目录。若历史 worktree 自身有无法安全处理的 `.agents/skills` 或 `.codex/skills`，只报告该 worktree，继续修复其余目标。

## 本机忽略

用户明确要求项目级技能不纳入 Git。完成生成时：

1. 仅更新目标仓库的 `.git/info/exclude`，确保同时存在 `.agents/` 与 `.codex/`。
2. 不修改受版本控制的 `.gitignore`。
3. 用 `git check-ignore .agents/.keep .codex/.keep` 验证项目级技能被忽略。

本机忽略是正确的；不要为了让 linked worktree 使用技能而取消 `.agents/` 或 `.codex/` 忽略，也不要要求提交技能。应通过上述软链接提供访问。

关联仓库只有在其各自会生成 `.agents/` 或 `.codex/` 内容时才需要配置本机忽略；不要修改无关仓库。

## 四个项目级技能的最低行为

- `worktree-dev`：仅在用户明确要求新建功能 worktree 组时，从每个已确认仓库的基线分支创建功能分支与 worktree；创建时必须同时持久化中文功能名；用户仅提供功能组名称时，以创建完成为终点，不自行开始开发；拒绝环境分支，并拒绝在既有业务 worktree 内再次创建；使用运行时端口覆盖而非修改受跟踪配置。建组遇同名残留本地功能分支时必须分流：先 `fetch` 基线再判定，已并入远端基线的属幽灵分支（内容零丢失），自动删除后重建；未并入远端的一律报错拒绝建组（可能含未发布工作，须人工核清去向），不得静默删除。
- `worktree-update`：只在干净功能 worktree 中合并最新基线分支；默认使用 merge，不重写已发布历史。
- `worktree-push`：从功能 worktree 发布，按该仓库确认的分支链路逐级推送；使用临时发布 worktree；无论成功、失败或中断都回收本次 `.publish-*` 临时目录；完成后让原功能 worktree 快进到最新开发基线，且不切换原分支或调用者目录。
- `worktree-clean`：先巡检所有已确认仓库，并在每行与最终汇总同时展示英文 feature key 和中文功能名；仅在用户选择后删除业务 worktree。含未提交改动、未完成发布链路或 detached 的 worktree 必须单独展示风险并获得明确确认；历史 `.publish-*` 临时目录在实际 clean 时自动回收，当前会话正处于其中时跳过并报告。`--apply` 完成目录删除后必须执行组回收三件套：清理**所有**指向本组的会话绑定文件（组已删除，任何指向它的绑定都是悬空绑定，不限当前会话）；删除各仓库已并入远端基线的本地功能分支（`codex/<key>`）；未并入远端的分支保留并警告。巡检模式必须额外列出悬空绑定（指向已不存在组目录的绑定文件）。

默认限制最多 10 组业务 worktree。`worktree-dev` 必须按功能 key 统计所有关联仓库的并集，排除 `.publish-*` 临时 worktree；达到上限时拒绝创建并引导用户先使用 `worktree-clean`。`worktree-clean` 必须显示当前组数与上限，并在同一组数回报中列出每个功能组的中文名和英文功能 key；无功能组时明确显示“当前组：无”。用户明确指定其他数值时才可覆盖该默认值。

所有技能都必须支持 `--dry-run`，并对关联仓库的缺失、脏状态、环境分支、发布链路错误和 worktree 数量上限给出清楚的失败信息。

## 验证与交付

生成后执行：

```bash
bash -n .codex/skills/worktree-*/scripts/*.sh
git check-ignore .agents/.keep .codex/.keep
```

至少运行四个脚本的 `--help`；若已有可用的干净功能 worktree，再为对应操作运行 `--dry-run`。不要为了验证而创建、发布或清理真实业务 worktree。

若已有业务 worktree，必须从其中执行 `worktree-dev --dry-run <任意新-key>`，确认其因“已在业务 worktree”而失败，且业务组数量不变。

若已有 linked worktree，首次初始化可先运行 repair 脚本的 `--dry-run`；历史项目再次初始化且用户确认覆盖后，必须实际运行 repair 脚本。随后确认项目主工作区和每个 linked worktree 的 `.agents/skills` 均是指向项目技能源的软链接、可读取 `worktree-push/SKILL.md`，并在每个 linked worktree 中验证 `.agents/`、`.codex/` 均被本机忽略。

最终报告已确认的关联项目与端类型、生成路径、本机忽略验证结果，以及未配置的可选能力。
