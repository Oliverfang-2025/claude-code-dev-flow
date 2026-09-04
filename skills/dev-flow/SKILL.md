---
owner: "oneHealer"
source: "claude-code-dev-flow"
name: dev-flow
description: "Use when user starts a non-trivial development task (new module, refactor, multi-file change) and wants orchestrated workflow from design to commit. Routes by complexity: quick (S, 1-3 files) / standard (M, 4-15 files) / full (L, 16+ files). Standard/full require test-doc-driven full P0 E2E and separate business closure verification; smoke tests are not enough. Triggers: '/dev-flow', '/dev-flow:*', 'Dev-flow:full', 'orchestrated dev workflow', '从设计开始', '完整流程', '完整E2E', '业务验证'. Skip for: single-line fixes, doc-only changes, exploration questions."
version: "3.2.0"
phase_index: "phases/_index.yaml"
---

# Dev-Flow: 通用开发全流程编排

> 使用 `/dev-flow:{phase}` 触发对应阶段。Phase 元数据以 `phases/_index.yaml` 为单一真源，通过 flow-state 文件追踪进度。
> dev-flow v2.0 起为多平台自包含插件：项目通过 `.dev-flow/config.md` 注入差异，本体不绑定具体技术栈，内置 superpowers 方法论。

## Phase Index 单一真源

`phases/_index.yaml` 是 phase 编号、slug、命令、skill、执行文件、描述、前置关系和 preset 链的权威来源。

- 新增、删除、重命名或重排 phase 时，先改 `phases/_index.yaml`。
- 子 skill frontmatter 保留 `phase_index_ref` 指针；解释性描述以 `_index.yaml` 为准。
- 本文件中的阶段速查表、preset 链和下一步映射必须从 `_index.yaml` 同步；如有冲突，以 `_index.yaml` 为准。

## 项目配置加载（启动时第一步）

任何 `/dev-flow:*` 命令触发时，**第一步必须**：

1. `Read .dev-flow/config.md`（项目根目录）
2. 解析 frontmatter（YAML）为变量字典 `config`
3. 如配置了 `environments`，按 `顶层配置 -> environments.base -> environments.${DEVFLOW_ENV}` 深度合并为有效配置；未配置时保持顶层配置不变
4. 后续 Read phase / prompt 文件时，遇 `{{config.path.to.value}}` 占位符 → 用有效 config 替换
5. 缓存解析结果，整个会话期内有效
6. **记录 skill 安装路径**：确定本 skill 的安装根目录（即包含 `phases/`、`prompts/` 等子目录的目录），写入 flow-state 的 `skill_base` 字段。后续所有子 skill 的 `Read phases/NN.md`、`Read prompts/xxx.md` 等引用必须使用 `{skill_base}/phases/NN.md` 绝对路径，确保在 worktree 模式下路径不失效

### 配置缺失处理

| 情况 | 行为 |
|------|------|
| `.dev-flow/config.md` 不存在 | 引导用户复制 `.dev-flow.config.example.md` 修改 |
| 必填字段缺失（project / stack / build / paths）| 列出缺失字段 → 向用户提问 |
| 占位符引用未定义字段 | 警告 + 用 `<MISSING:foo.bar>` 替换继续 |

完整 schema 见同目录 `.dev-flow.config.example.md`。

## Evidence Contract

Dev-flow is the orchestration layer. It must record concrete evidence instead of relying on verbal completion claims.

- No implementation without a failing test/probe or documented baseline check first.
- No bug fix without root-cause evidence: reproduce, trace the failing layer, compare with working local patterns, then patch.
- No phase may be marked `completed`, `failed`, or `skipped` with empty evidence.
- A skipped phase/gate must record a concrete reason and user-visible risk or acceptance.
- Phase 09 must consume Phase 03 test-doc and execute every listed P0 case; smoke/auth/route checks are environment gates only.
- Phase 10 must map E2E/API/SQL evidence to business closure claims: user journey, workflow/state transition, history/version stability, permissions, and data pollution/isolation.

## 任务分类（v3.2 起，先于预设路由；来源 superpowers v6.3 brainstorming 仪式分级）

收到任务后**第一个动作是把分类说出口**（"这看起来是 bounded，我会给个聊天内短设计"），用户可当场改判。

| 分类 | 判据 | 走法 |
|------|------|------|
| **spike**（可行性问题） | 问题是"能不能/可不可行"，产出是**答案不是代码** | 不进 flow：2-3 句呈现问题+探针计划 → 点头 → 以最廉价方式调查 → 报告建议。任何写出的代码**永久标记 throwaway**（"spike 能跑所以留下"是红旗——留代码是新请求，重新分类） |
| **bounded**（既有流程小改） | 改的是**本仓库已存在流程**（衡量的是仓库，不是你的熟悉度——"我懂这类 app"不算）；1-3 文件、无新接口、无状态机 | 聊天内短设计（几句到几段，含边界与风险）→ **停下等明确 yes（硬门，与 architectural 同级不缩放）** → 跳过文档工件与 worktree：feature 分支直接 `/dev-flow:implement`（消费聊天内设计）→ `/dev-flow:code-review` → `/dev-flow:commit`；flow-state 仍创建（进度与裁决可追溯），design/plan 字段填"(bounded) 聊天内设计" |
| **architectural**（默认） | 新项目 / 新子系统 / 改公共接口 / 跨模块 / 涉状态机或数据迁移 | 走下方三档预设路由（quick/standard/full），产出正式 design/plan 文档 |

**棘轮规则**：mid-task 发现隐藏复杂度只能**升档**（bounded → architectural：停下说明，补文档流程），永不降档；两可之间**取重的**。"贴个标签跳过工作"本身就是疑心信号。

## 三档预设路由

| 预设 | 适用 | 跑哪些 Phase | 入口 |
|------|------|------------|------|
| **quick** | S：1-3 文件 / 已知模式 | 01 → 04 → 05 → 06 → 07 → 11 | `/dev-flow:quick` |
| **standard** | M：4-15 文件 / 1-2 模块 | 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 → 10 → 11 | `/dev-flow:standard` |
| **full** | L：16+ 文件 / 3+ 模块 | 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 → 10 → 11 | `/dev-flow:full` |

不确定时倾向 standard；新手首次使用建议先 quick，再升级 standard/full。quick 不是“跳过流程”，而是轻量流程：仍创建 design/plan/worktree/flow-state，但跳过设计专家评审、测试文档、E2E、merge-verify。

### 复杂度多维加权（行业/项目自定义）

默认路由按文件数（`config.complexity_thresholds`）。当 `config.complexity_factors.custom[]` 中任一项 `enabled: true` 时，按该项 `weight` 累加复杂度档位（默认 +1，quick→standard→full，最高 full），避免纯文件数低估领域复杂度。通用项目不填 `complexity_factors` → 行为不变（仍纯文件数路由）。

| 字段 | 含义 | 要求 |
|------|------|------|
| `custom[].id` | 项目自定义复杂度因子 ID | 稳定、可审计，例如 `domain_state_machine` |
| `custom[].enabled` | 是否启用该因子 | `true` 时参与加权 |
| `custom[].weight` | 加权档位 | 默认 1；不建议超过 2 |
| `custom[].reason` | 为什么加权 | 写业务风险，不写行业硬编码字段名 |

> 多个 custom factor 同时启用时累加，但封顶 full。详见 `.dev-flow.config.example.md §complexity_factors`。

## 阶段速查

> 同步自 `phases/_index.yaml`。更新 phase 元数据时，不要直接改表而忘记同步索引。

| # | 命令 | 做什么 | 前置 / 独立性 |
|---|------|--------|--------------|
| 01 | `/dev-flow:design` | 交互式需求梳理，产出 13 章设计文档 | 新任务起点 |
| 02 | `/dev-flow:review` | 动态专家评审设计文档（基底 CTO+PM+架构师+审计 + 技术域 + AI） | 需 01 |
| 03 | `/dev-flow:test-doc` | 设计文档生成测试用例、幂等数据 SQL 和验收映射 | 需 02 |
| 04 | `/dev-flow:plan` | 防幻觉核实，产出任务级实施计划 | quick 需 01；standard/full 需 03 |
| 05 | `/dev-flow:worktree` | 创建隔离 git worktree 并初始化环境 | 需 04 |
| 06 | `/dev-flow:implement` | 按计划执行代码修改并做模块级编译验证 | 需 05 |
| 07 | `/dev-flow:code-review` | 动态专家审查 git diff（基底 + 技术域/devops/AI），Critical 自动修复 | 编排中需 06；也可手动触发 |
| 08 | `/dev-flow:merge-verify` | worktree 合并回主工作区并做编译验证 | 需 07 |
| 09 | `/dev-flow:e2e` | 消费测试文档生成并执行 Playwright E2E，输出报告 | 需 08 |
| 10 | `/dev-flow:verify` | 业务闭环验证，核对审计路径、用户动线、前后端和数据闭环 | 需 09 |
| 11 | `/dev-flow:commit` | 原子提交拆分，不自动 push | quick 需 07；standard/full 需 09 |
| 12 | `/dev-flow:update` | 检查并安装 dev-flow 更新 | 独立 |
| 13 | `/dev-flow:submit-learnings` | 经验数据去重，合并到 learnings 并提交 | Phase 11 后推荐 |
| 14 | `/dev-flow:deploy` | 部署发布编排：预检→门禁→回滚声明→部署→健康检查（config.deploy.enabled 时可用） | 独立 |
| 15 | `/dev-flow:arch-scan` | 架构体检与重构立项：热点定位→五类摩擦→删除测试→报告→立项或 ADR（只读） | 独立 |

## 内置能力库

dev-flow v2.0 自包含，不依赖外部 superpowers 插件。所有能力内嵌于子 skill 中：

| Verifiers（主动验证）| `verifiers/` | build / quality-gate / schema-preflight / frontend-audit |
| Patterns（按 stack 启用）| `patterns/` | orm/mybatis · frontend/{vue2-element,vue3,react} · backend/ruoyi-error · language/jdk8-compat · workflow/{fullstack-module,coding-standards} |
| Helpers（工具）| `helpers/` | module-nav · db-query · e2e-playwright-patterns |
| E2E 测试 | `skills/dev-flow-e2e/` | Playwright 全流程 + 模板 |
| 用户视角走查 | `skills/dev-flow-user-walkthrough/` | 角色旅程 · 按钮覆盖 · UX 启发式 · 修复计划 |
| 插件贡献 | `skills/dev-flow-plugin-contribution/` | 上游分支边界判断 · 元数据验证 · MR 证据 |
| 系统化调试 | `skills/dev-flow-debug/` | 任意 bug 调试：根因调查 + SRE排查树 / Five Whys / git bisect + 5 语言工具链（独立触发，无需 flow-state）|

按 `{{config.stack.*}}` + `{{config.patterns_enabled}}` 启用对应内容。若 `patterns_enabled` 中存在 `<domain>/<pattern>` 或 `<domain>/*`，且 `patterns/<domain>/gates.md` 存在，则读取该 gates 文件追加本领域 gate、route、redline tests 和 complexity hints；核心流程不得直接写入领域专用规则。

## 执行流程

1. **加载项目配置** — `Read .dev-flow/config.md` → 缓存 config（见上方）
2. **解析参数** — 提取阶段名（第一个冒号后的词）和剩余参数
3. **无参检测** — 没有阶段名 → 执行「无参调用行为」
4. **查找/创建 flow-state**：
   - 扫描 `{{config.paths.plan_dir}}*-flow-state.md`
   - 找到未完成 → 继续；design 阶段且无活跃 → 创建新；其他阶段且找不到 → 提示先 `/dev-flow:design`
5. **前置检查** — 验证前置阶段 = `completed`（code-review 除外）
6. **调用子 skill** — Skill("dev-flow:{phase}") 或 Read 对应 skill 文件
7. **子 skill 执行** — 严格按 phase 文件步骤
8. **更新 flow-state** — 完成时调用 `phases/_common.md §update-flow-state`
9. **提示下一步** — 输出本阶段完成 + 下一步建议命令（根据当前 preset）

## 预设差异矩阵

standard 和 full 走相同的阶段链，但 **gate 严格度不同**。各子 skill 通过读取 flow-state 中的 `preset` 字段决定行为：

| 维度 | quick | standard | full |
|------|-------|----------|------|
| 设计评审 | 跳过 | 1 轮动态专家（基底+技术域+AI） | 2 轮：第 1 轮动态专家 → 修复 → 第 2 轮交叉验证 |
| 代码审查 | 1 视角精简 | 1 轮动态专家（architect+audit+技术域/devops/AI） | 全相关专家 + Critical 自动修复后再 1 轮抽查 |
| E2E 门禁 | 跳过 | P0 100% + P1 100% | P0 100% + P1 100% + P2 ≥ 80% |
| merge-verify | 跳过 | 合并 + 编译验证 | 合并 + 编译验证 |
| Phase 10 (verify) | 跳过 | 必跑（gate；领域 gates 注册 hard gate 时按其加严） | 必选（gate） |
| Iron Law | 无 | 无 | Phase 01 确认后无人值守，02-11 不暂停 |

子 skill 读取 preset 的方式：`Read flow-state → 提取 preset 字段 → 按 preset 选择对应行为分支`。

## 预设编排（Preset Orchestration）

当用户触发 `/dev-flow:quick`、`/dev-flow:standard` 或 `/dev-flow:full` 时，**自动按序执行整条链**：

> Preset phase 链同步自 `phases/_index.yaml.presets`。

```
quick:    01 → 04 → 05 → 06 → 07 → 11
standard: 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 → 10 → 11
full:     01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 → 10 → 11
```

### standard/full 验证铁律

- Phase 09 必须读取 Phase 03 test-doc，逐条枚举并执行其中所有 P0 TC；只跑登录、路由、冒烟、单条 happy path，不能标记 E2E completed。
- test-doc 中的 P0 期望如果暴露产品缺口，必须回到实现阶段补齐或标记 BLOCKED；禁止把测试缩小成当前代码已经支持的范围。
- Phase 09 完成证据必须包含 P0 总数、通过数、执行命令、session/report 路径、失败归因或 blockers。
- Phase 10 是业务闭环验证，不是重复一句“测试通过”。必须把 E2E/API/SQL 证据映射到真实业务声称，例如发起人动线、审批状态、历史版本不变、权限隔离、生产表不被污染。
- 用户明确要求重启前后端时，先重启并做登录/路由可达性复检，再跑完整 E2E 与 Phase 10 验证。

### full 预设强制性规则（Iron Law）

`/dev-flow:full` 启动时，必须向用户展示以下规则并获得明确同意后才能开始执行：

```
⚠️  Full 模式强制性规则：

1. Phase 01 (design) 是唯一与您交互确认的阶段
   - 所有需求问题将在 design 阶段逐一与您确认
   - 您的需求确认是后续所有阶段的唯一依据

2. design 文档经您确认输出后，进入无人值守执行模式
   - Phase 02 ~ 11 将自动按序执行，不再暂停等待您的确认
   - 每个阶段完成后输出进度：✅ Phase NN: {name} 完成 → 自动进入 Phase NN: {next_name}
   - 仅在阶段失败（BLOCKED）时暂停等待您的指示

3. 所有阶段必须严格按序执行，不得跳过任何阶段
   - 跳过 = 违反 Iron Law，等同于未验证就声称完成

确认开始？(输入 "确认" 或描述您的需求)
```

**full 预设交互模式切换**：

| 阶段 | 模式 | 行为 |
|------|------|------|
| Phase 01 design | **交互模式** | 逐一提问，等待用户回答；方案对比，等待用户选择；设计文档输出，等待用户审批 |
| Phase 02 ~ 11 | **无人值守模式** | 自动按序执行，仅输出进度和结果；失败时暂停；成功时自动进入下一阶段 |

**无人值守模式下的唯一例外**（允许暂停）：
- 阶段执行失败且无法自动恢复（BLOCKED）
- 需要用户提供外部信息（数据库密码、API Key 等）
- 需要用户手动解决 git 冲突

### 编排规则

1. 在 flow-state 中记录当前 preset（`preset: quick` / `standard` / `full`）
2. 每个阶段完成后，读取 flow-state 中的 preset，确定下一个阶段
3. **自动调用下一个子 skill**（不等用户手动输入下一个命令）
4. 遇到 BLOCKED / 用户拒绝 → 暂停编排，输出当前状态
5. 每个阶段完成时输出：`✅ Phase NN: {name} 完成 → 自动进入 Phase NN: {next_name}`

### preset 感知的下一步映射

> 下一步映射由 `phases/_index.yaml.presets` 推导；新增或改名 phase 时先更新索引。

| 当前阶段完成 | quick 下一步 | standard/full 下一步 |
|-------------|-------------|---------------------|
| 01 design | 04 plan | 02 review |
| 02 review | — | 03 test-doc |
| 03 test-doc | — | 04 plan |
| 04 plan | 05 worktree | 05 worktree |
| 05 worktree | 06 implement | 06 implement |
| 06 implement | 07 code-review | 07 code-review |
| 07 code-review | **11 commit** | 08 merge-verify |
| 08 merge-verify | — | 09 e2e |
| 09 e2e | — | 10 verify |
| 10 verify | — | 11 commit |
| 11 commit | 🎉 完成 | 🎉 完成 |

**无 preset 预设的单阶段调用**（如 `/dev-flow:design`）：
- 执行单个阶段
- 完成后根据 flow-state 中的 preset（如有）建议下一步
- 无 preset → 建议完整的 standard 链下一步
## 无参调用行为

用户输入 `/dev-flow` 不带阶段参数时：

1. **扫描活跃 flow-state**：`Glob {{config.paths.plan_dir}}*-flow-state.md`
2. 有活跃 flow-state →
   - **只有一个**：验证完整性（见下方 flow-state 容错）→ 输出进度概览（已完成 / 进行中 / 待办 phase）
   - **有多个（并发 flow）**：列出全部活跃 flow（flow-id + 当前 Phase + 最近更新时间），**必须由用户点名 flow-id 再继续**——不做自动选择（选错 flow 会把进度写进别人的状态文件）；此为硬规则
3. 无活跃 → 输出可用操作清单
4. **询问用户意图**

## flow-state 容错

读取 flow-state 时执行完整性校验：

1. **文件非空** — 空文件 → 提示 "flow-state 损坏，建议删除后重新 `/dev-flow:design`"
2. **包含 Phase 状态** — 优先识别 `## Phase Status` 表；旧文件可兼容 `### Phase NN` 段落；两者都没有则视为损坏
3. **Preset 可识别** — `preset:` 字段为 `quick` / `standard` / `full` 之一 → 缺失则默认 `standard`
4. **损坏恢复** — 提示用户选择：`1) 删除并重新开始 2) 手动修复 flow-state`

## flow-state 文件命名

格式：`{{config.paths.plan_dir}}YYYYMMDD_NN_xxx-flow-state.md`
- `YYYYMMDD`：创建日期
- `NN`：当日序号
- `xxx`：功能简称

## 特殊规则

- `/dev-flow:code-review` 任意阶段触发，不要求前置
- `/dev-flow:debug` 任意阶段触发，不要求 flow-state，不在 preset chain（独立调试工具，详见 `skills/dev-flow-debug/SKILL.md`）
- `/dev-flow:design` 总是创建新 flow-state（新任务）
- 阶段依赖不满足 → 提示先做缺失阶段
- quick/standard 预设：用户坚持跳过 → 标记 skipped 后继续
- full 预设：不得跳过任何阶段（Iron Law），跳过 = 终止流程

## 详细规则索引（按需 Read）

| 主题 | 路径 |
|------|------|
| 无人值守模式 / 质量门控 / 错误处理 | `references/auto-mode.md` |
| 学习数据 / 度量 / PR 提交流程 | `references/learning-pipeline.md` |
| Phase 共享步骤（load-learning / capture / update-state / Gate） | `phases/_common.md` |
| 配置文件完整 schema | `.dev-flow.config.example.md` |

## PowerShell Evidence Helpers

Windows / Codex / Claude Code users can run these helpers from the project root after dev-flow is installed:

```powershell
powershell -ExecutionPolicy Bypass -File <dev-flow-install>\scripts\doctor.ps1
powershell -ExecutionPolicy Bypass -File <dev-flow-install>\scripts\dev-flow-verify.ps1
powershell -ExecutionPolicy Bypass -File <dev-flow-install>\scripts\dev-flow-status.ps1
powershell -ExecutionPolicy Bypass -File <dev-flow-install>\scripts\dev-flow-new.ps1 -Name "feature-name"
powershell -ExecutionPolicy Bypass -File <dev-flow-install>\scripts\dev-flow-set-phase.ps1 -Phase 10 -Status completed -Evidence "business closure evidence"
powershell -ExecutionPolicy Bypass -File <dev-flow-install>\scripts\dev-flow-log.ps1 -Type verification -Command "mvn test" -Result "passed" -Note "affected tests passed"
powershell -ExecutionPolicy Bypass -File <dev-flow-install>\scripts\dev-flow-log.ps1 -Type redgreen -Task "mapper field mapping" -Red "API field missing" -Green "API field returned" -Note "field chain verified"
powershell -ExecutionPolicy Bypass -File <dev-flow-install>\scripts\dev-flow-log.ps1 -Type rootcause -Issue "saved field lost" -Layer "Mapper XML" -Evidence "SELECT fragment missed column" -Fix "add ResultMap and SELECT column"
powershell -ExecutionPolicy Bypass -File <dev-flow-install>\scripts\dev-flow-summary.ps1
```

These scripts are record-keeping helpers, not substitutes for engineering judgment.

## 版本

当前：3.2.0（2026-09-01 上游方法论融合）
- v3.1.0 → v3.2.0：① 八项注入（frontier 提问/plan 双块/可证伪三问/receiving 反应链/merge 五步法+收尾硬规则/rulings 账本/debug 回路体系）；② 任务分类三级分流 + /dev-flow:arch-scan；③ writing-for-agents 文档标准 + session-start compact 重注入
- v3.1.0（2026-09-01 测试金字塔补强 + phase 14 部署发布编排）
- v3.0.0 → v3.1.0：① unit-tests 执行型 checker（单测/集成/覆盖率门，delivery/push 自动执行）；② phase 14 /dev-flow:deploy 部署发布编排（预检→门禁→回滚声明→部署→健康检查，config.deploy.enabled）
- v3.0.0（2026-09-01 完整工程开发整套 skill：gates 执行保障层 + requirements 需求池 + 配置通用化）
- v2.3.0 → v3.0.0：① gates 执行保障层（6 checker + verify-change 四 profile + push 门禁 + 编辑期拦截，默认关）；② requirements 需求池模块 + /dev-flow:to-spec；③ 配置纯净化（paths 字段更名 BREAKING + OSAT-X 品牌统一）+ 文档一致性 CI 门禁
- v2.2.1 → v2.3.0：① phase 重编号 + merge-verify 提前到 08；② 10 角色动态专家组 + AI 领域 patterns（config.ai.enabled 控制）；③ /dev-flow:debug 独立调试 skill（SRE排查树 / Five Whys / git bisect + 5 语言工具链）
- v1.0.0 → v1.1.0：phase 自包含化（解外部 skill 调用）
- v1.1.0 → v1.2.0：通用插件化（71 处硬编码 → 占位符；13 个 L1 skill 复刻）
- v1.2.0 → v2.0.0：多平台插件 + 子 skill 拆分 + superpowers 方法论内嵌 + 自包含
- v2.0.0 → v2.0.1：13 个子 skill 完整化 + superpowers 10 方法论整合 + Full Iron Law
- v2.0.1 → v2.0.2：E2E 方法论合并 + Phase 解耦 + 5 模板升级 + checkpoint tag
- v2.0.2 → v2.1.0：治理规则泛化（完成证据+澄清阈值+重构纪律+Feedback生命周期+产物路径+文档状态机）+ pre-commit hook
- v2.1.0 → v2.1.1：技能目录 Unicode 归一化为 kebab-case + 专家组审计修复 9 项
- v2.1.1 → v2.1.2：README 同步更新 + 全量编码修复
- v2.1.2 → v2.2.0：可选行业 pattern + G7 数据完整性硬门 + fallback 治理规则
- v2.2.0 → v2.2.1：状态层/doctor/pre-commit/CI/安全/可观测/DB/前后端门禁与上手路径加固

安装路径（各平台）：
- Claude Code: `.claude/skills/dev-flow/`
- Codex: `.codex/skills/dev-flow/`
- Gemini CLI: gemini-extension.json 注册
- Copilot CLI / Cursor: 插件注册
