# Phase 01 — Design

> Trigger: `/dev-flow:design` or automatic first phase of dev-flow.

## Objective

Gather requirements interactively and produce a comprehensive design document following the 8-point structure with 13 chapters.

## Upstream Dependency

- **brainstorming** skill — 提供交互式需求梳理方法论
- 更新策略：运行时调用，上游更新自动生效，无需同步

## Step-by-Step Instructions

### Step 0: Load Learning Context

Read `state/learnings.md` from the dev-flow skill directory. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 1: Initialize Flow State

Create a flow-state tracking file:

- **Path**: `PLAN/YYYYMMDD_NN_xxx-flow-state.md`
- **Content**: Use the template from `state/flow-state.md`
- Initialize all 10 phases with status `pending`
- Set Phase 1 status to `in_progress`

### Step 2: Load Design Template

Read `prompts/design-template.md` to get the output skeleton structure. This template defines the mandatory 13-chapter format incorporating the 8 key points of software requirements.

### Step 2.5: Generate UI/UX Design System (via ui-ux-pro-max skill)

**调用 ui-ux-pro-max skill**，为本次需求生成专属 UI/UX 设计系统推荐：

```
Skill("ui-ux-pro-max:ui-ux-pro-max")，附加以下约束：
1. 产品类型: 根据需求描述确定（如 MES/工业仪表盘/仓储管理等）
2. 技术栈: 根据项目实际情况选择 --stack 参数（如 vue）
3. 产出格式: markdown
4. 重点关注:
   - 适合工业/制造场景的 UI 风格推荐（从 84 种风格中选取）
   - 配色方案（主色、辅色、强调色、背景色、前景色等完整色板）
   - 字体推荐（标题字体 + 正文字体 + mood）
   - UX 交互模式（从 98 条 UX 准则中筛选适用的）
   - 反模式警告（应避免的设计模式）
```

**运行时引用，不嵌入逻辑**。ui-ux-pro-max 更新后自动生效（新风格、新配色、新 UX 准则）。

**产出注入**：将 ui-ux-pro-max 返回的设计系统推荐写入设计文档的 `§11a UI/UX 设计系统` 章节（见 design-template.md），包含：
- 推荐风格名称 + 选择理由
- 完整色板（CSS 变量格式）
- 字体方案（含 Google Fonts 链接）
- 交互模式建议
- 反模式清单

**注意**：如果本次需求不涉及前端 UI 变更（如纯后端 API、纯 DDL 变更），跳过本步骤，在设计文档中标注 `§11a: N/A（本次变更不涉及前端）`。

### Step 3: Invoke Brainstorming Skill

**调用上游 skill**，传入用户的需求描述和 dev-flow 的定制要求：

```
Skill("brainstorming")，附加以下约束：
1. 产出文档必须遵循 prompts/design-template.md 的 13 章结构
2. 产出文档保存到 PLAN/YYYYMMDD_NN_xxx-design.md
3. 必须执行防幻觉协议（先 Read 实际代码再引用）
4. 每个场景必须包含：主流程 ASCII 图 + 异常分支 + 边界 case
5. 每个功能必须附带输入输出 JSON 数据样本
6. 前端页面必须附带 ASCII 线框图 + 字段交互规则
```

**防幻觉协议（brainstorming 执行过程中，Claude 必须遵守）**：

- **Backend**: `Read` 实际 Java 文件确认类签名、import 路径、包结构
- **Database**: 查询实际 DB schema 确认字段名、约束、枚举
- **Frontend**: Read 实际 Vue 文件确认组件名、API 调用、权限指令
- **禁止凭记忆写代码引用** — 所有引用必须先确认

### Step 4: Dev-Flow Gate Verification

brainstorming 完成后，读取产出的设计文档，执行 dev-flow 专属的完整性校验：

1. **13 章完整性检查**：所有章节无空白占位符
2. **场景完整性**：每个场景有主流程 + 至少 2 个异常分支 + 至少 2 个边界 case
3. **数据样本完整性**：每个功能有输入输出 JSON
4. **线框图完整性**：每个页面有列表页 + 弹窗线框图
5. **数据闭环验证 SQL**：包含可执行的数据流转验证
6. **引用真实性**：所有引用的文件路径已确认存在

**如果 gate 未通过**：补充缺失内容，直到全部满足。

### Step 5: Update Flow State

- Phase 1 status: `completed`
- Record design-doc path

### Step 6: Prompt User

```
设计文档已完成，建议下一步: /dev-flow:review
```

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
