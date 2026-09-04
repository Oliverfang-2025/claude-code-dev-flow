# Phase 01 — Design

> Trigger: `/dev-flow:design` or automatic first phase of dev-flow.

## Objective

Gather requirements interactively and produce a comprehensive design document following the 8-point structure with 13 chapters.

## Required Reading

执行本 phase 前必须先 Read 项目级真源（M/L 级强制；quick 可按轻量范围裁剪读取深度，但不跳过本 phase）：

1. `{{config.project_rules.anti_hallucination}}` — Phase 0 引用清单门控；写表/字段/方法名前必须 Read/Grep 核实，禁止凭记忆；如未配置则 Read `{skill_base}/references/governance/design-plan-anti-hallucination.md`（框架默认）
2. `{{config.project_rules.compliance_ux_gate}}` — 合规闭环 + 操作闭环 + 对齐三 Gate；M/L 级业务模块 PLAN 必含 §14 审计应答卡片与操作动线；如未配置则 Read `{skill_base}/references/governance/design-compliance-ux-gate.md`
3. `{{config.project_rules.schema_preflight}}` — 涉及表结构描述时执行 Step 1 SNAPSHOT，禁止凭记忆写字段类型/约束；如未配置则 Read `{skill_base}/references/governance/schema-preflight.md`
4. `{{config.project_rules.doc_lifecycle}}` — 文档命名/状态/归档规范；如未配置则 Read `{skill_base}/references/governance/doc-lifecycle.md`

> **缺失处理**：任一 rule 既未在 `config.project_rules` 配置、对应 `.claude/rules/` 文件也不存在时，dev-flow 输出 WARN 并降级 Read `{skill_base}/references/governance/{同名}.md` fallback（不静默跳过）。详见 `phases/_common.md §required-reading`。

## Step-by-Step Instructions

### Step 0: Load Learning Context

> 详见 `phases/_common.md §load-learning`

Read `.dev-flow/learnings.md` from the project root. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

> 需求池衔接：若项目启用 requirements_pool（config）且本 flow 对应某个 REQ-NNN（规格状态 READY），AC 只读自其 PRD「验收标准（已确认）」章节；design doc 头部 Requirement 行与 flow-state 的 requirement_id 必须回写该 ID。无池项目跳过本条。

### Step 1: Initialize Flow State

Create a flow-state tracking file:

- **Path**: `PLAN/YYYYMMDD_NN_xxx-flow-state.md`
- **Content**: Use the template from `state/flow-state.md`
- **Tool**: use `scripts/dev_flow_state.py new` (or `scripts/dev-flow-new.ps1`) so creation is atomic and sequence-safe
- **Anchors**: write `primary_repo_root` + `flow_state_abs_path` + `skill_base` as absolute paths with forward slashes at creation time
- Initialize all workflow phases listed in `state/flow-state.md` (13 phases: 01-13) with status `pending`
- Set Phase 1 status to `in_progress`

### Step 2: Load Design Template

Read `prompts/design-template.md` to get the output skeleton structure. This template defines the mandatory 13-chapter format incorporating the 8 key points of software requirements.

### Step 3: Write Design Document

按照 `prompts/design-template.md` 的 13 章结构，通过交互式问答梳理需求，产出设计文档。

**提问协议（frontier 批量式，v3.2 起）**：

把决策空间看作设计树，按「轮次」提问而不是一次一问：

1. **计算 frontier**：前置已定、现在就能问的所有问题构成本轮 frontier（依赖本轮未定答案的问题属于后续轮次，不提前问）
2. **一轮批量抛出整个 frontier**：每个问题编号、可多段多选、**必须附自己的推荐答案**（用户可以只回"全部同意"）
3. **事实归 agent、决策归用户**：frontier 中需要环境事实的问题（文件是否存在、现有字段名、依赖版本）自己 Read/Grep 查证，不问用户；查证中的探索视为未定前置，只挡它的下游问题，其余照问
4. 用户答复后重算 frontier，进入下一轮；**frontier 为空（每条分支都有明确答案，无静默假设）才算澄清完成**
5. 与 `_common.md §clarification-threshold` 的 5 必问场景叠加生效：必问场景必须出现在 frontier 中，不得以推荐答案替代用户确认

**领域副产物（澄清即落盘，见 `helpers/domain-glossary.md`）**：

- 用户敲定 canonical 术语 → 追加进根 `CONTEXT.md`（惰性创建），近义词列入 `_Avoid_`
- 用户拍板满足 ADR 三条件（难逆转/无上下文会困惑/真实权衡）的取舍 → 落 `docs/adr/ADR-NNN`
- 两者都是 design 的正式产物，review/test-doc/code-review 全程用统一语言

**低成本验证可选通道（疑点不宜靠问答收敛时）**：

- **逻辑/状态模型疑点**（状态机分支、计算口径）：写单 HTML 文件原型（免费按钮 + 分步引导），给业务用户实际按一遍验证流转——原型标记 throwaway，不进主干
- **UI 形态疑点**（布局/信息密度）：在既有页面同一路由挂 `?variant=` 参数切 3 个（上限 5）radical 不同的变体对比
- 原型规则：一条命令可跑、默认无持久化、无测试无抽象；**验证过的决策折入设计文档，原型本体丢弃或进 throwaway 分支——main 只留被验证的决策**

**产出要求**：
- 保存到 `PLAN/YYYYMMDD_NN_xxx-design.md`
- 13 章全部填充实质内容，无空白占位
- 每个场景：主流程 + 2+ 异常分支 + 2+ 边界 case
- 每个功能：输入输出 JSON 数据样本
- 涉及前端时：ASCII 线框图 + 字段交互规则

**防幻觉协议（编写过程中必须遵守）**：
- Backend: Read 实际 Java 文件确认类签名、import 路径、包结构
- Database: 查询实际 DB schema 确认字段名、约束、枚举
- Frontend: Read 实际 Vue 文件确认组件名、API 调用、权限指令
- 禁止凭记忆写代码引用 — 所有引用必须先确认
- **领域规则来源核实（启用 `patterns/<domain>/gates.md` 时）**：设计涉专业参数、行业流程、合规规则或外部协议时，必须引用**外部权威源**（规范文档/设备手册/客户规范/协议标准），在 §相关参考章节列出引用编号+来源类型+文档名+章节页码+内容摘要。禁止凭记忆/经验编造领域规则。

**UI/UX 设计系统**：涉及前端 UI 时，在 `§11a` 章节沿用项目现有 `{{config.ui_system.framework}}` + `{{config.ui_system.style}}` 约定，指定状态色（参考 `{{config.ui_system.state_colors}}`）和特性级别色。纯后端/DDL 变更标注 `§11a: N/A`。

### Step 4: Dev-Flow Gate Verification

读取产出的设计文档，执行 dev-flow 专属的完整性校验：

1. **13 章完整性检查**：所有章节无空白占位符
2. **场景完整性**：每个场景有主流程 + 至少 2 个异常分支 + 至少 2 个边界 case
3. **数据样本完整性**：每个功能有输入输出 JSON
4. **线框图完整性**：每个页面有列表页 + 弹窗线框图
5. **数据闭环验证 SQL**：包含可执行的数据流转验证
6. **引用真实性**：所有引用的文件路径已确认存在
7. **可观测性设计**：§12.5 已填写；无相关改动时写 N/A 和判断依据

**如果 gate 未通过**：补充缺失内容，直到全部满足。

### Step 5: Update Flow State

- Phase 1 status: `completed`
- Record design-doc path

### Step 6: Prompt User

设计文档已完成，建议下一步（preset 感知）:
- quick preset: /dev-flow:plan
- standard/full preset: /dev-flow:review
- 无 preset: /dev-flow:review

### Step 7: Capture Learning

Record to flow-state's learning section:
- Design doc gaps found during gate verification
- Anti-hallucination issues (file paths that didn't exist, wrong assumptions)
- New business rules discovered during requirement gathering
- Template sections that were hard to fill
- UI/UX design system recommendations (which style was chosen, whether the auto-recommendation matched the actual need)

Format: `| {date} | {learning} | {trigger} | {prevention} |`

## Gate Conditions

- All 13 chapters filled (no blank placeholders)
- Each scenario has main flow + 2+ exception branches + 2+ boundary cases
- Each feature has JSON input/output samples
- Data closure verification SQL included
- All referenced file paths verified to exist
- §11a UI/UX 设计系统已填充（纯后端变更除外，标注 N/A）
- §12.5 可观测性已填充（无相关改动也必须写 N/A 和依据）


