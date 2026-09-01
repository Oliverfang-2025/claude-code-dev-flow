# Phase 04 — Implementation Plan

> Trigger: `/dev-flow:plan` or automatic after test document generation.

## Objective

Generate a detailed implementation plan with task-level granularity, verified file references, dependency ordering, and DDL script paths.

## Pre-conditions

- Phase 1 (design) completed
- quick preset: Phase 2 (review) and Phase 3 (test-doc) may be skipped by design
- standard/full preset: Phase 2 (review) and Phase 3 (test-doc) completed

## Required Reading

执行本 phase 前必须先 Read 项目级真源（M/L 级强制）：

1. `{{config.project_rules.anti_hallucination}}` — **完整 Phase 0**（如未配置则 Read `{skill_base}/references/governance/design-plan-anti-hallucination.md`）：引用清单 → 批量核实 → 输出差异表 → 硬性卡点；写 Task 前清单中所有 ⬜ 必须关闭
2. `{{config.project_rules.schema_preflight}}` — DDL 任务前执行 Step 2 DIFF（如未配置则 Read `{skill_base}/references/governance/schema-preflight.md`）；Change Manifest 嵌入 plan
3. `{{config.project_rules.agent_strategy}}` §实施前核实协议（如未配置则 Read `{skill_base}/references/governance/agent-strategy.md`） — 计划中每个 Task 的"30 秒检查"要求
4. `{{config.project_rules.doc_lifecycle}}` — 文档命名/状态/归档规范；如未配置则 Read `{skill_base}/references/governance/doc-lifecycle.md`

## Step-by-Step Instructions

### Step 0: Load Learning Context
> 详见 `phases/_common.md §load-learning`

Read `.dev-flow/learnings.md` from the project root. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 1: Anti-Hallucination Verification

**Before invoking the plan skill, verify all file references from the design doc:**

**Step 1.0: Graph-powered context（优先使用图谱，减少 Grep 开销）**

使用 `code-review-graph` MCP 工具预先获取上下文。如果图谱工具（get_minimal_context / query_graph）不可用，跳过本步，用 Grep 替代追踪调用链。

```
get_minimal_context(task="plan implementation for {feature name from design doc}")
```

对设计文档中每个将要修改的核心类/方法，调用：
```
query_graph(pattern="callers_of", node="{ClassName.methodName}")
query_graph(pattern="callees_of", node="{ClassName.methodName}")
```

将图谱返回的调用者列表作为 Step 1.3 Callers 验证的主要来源（替代全量 Grep）。

1. **File existence** — `Glob` each file path（按 stack 启用对应行）:
   ```
   Glob: {{config.paths.backend_src}}**/*.{{config.stack.language_ext}}
   Glob: {{config.paths.frontend_src}}**/*.{{config.stack.frontend_ext}}
   # 仅当 config.stack.orm == mybatis 时启用：
   Glob: {{config.paths.orm_mapping}}**/*.xml
   ```

2. **Import paths** — `Read` files to confirm actual package structure

3. **Callers** — 优先使用 Step 1.0 的图谱结果；图谱无结果时用 `Grep` 兜底

4. **New file parent dirs** — confirm parent directory exists

**If any verification fails: Stop-and-replan.**

**Step 1.5: 领域规则来源核实（强领域 gates 启用时）**

> 当 `config.patterns_enabled` 含 `<domain>/<pattern>` 或 `<domain>/*`，且 `patterns/<domain>/gates.md` 要求外部权威源时执行；通用项目跳过本步。

核实设计文档 §相关参考引用的外部权威源真实存在且引用准确（非凭记忆编造）：

1. **存在性核实**：design 引用的每个外部文档（工艺规范/设备手册/客户规范/协议标准）是否真实存在（文件/系统/URL 可达）
2. **章节准确性**：引用的章节号/页码与原文一致（打开文档核对，不假设）
3. **内容一致性**：引用的内容摘要与原文语义一致（未篡改/未断章取义）
4. **领域数值核实**：设计中的领域关键数值、协议编号、合规条款或阈值必须可追溯到权威源，禁止凭经验填

**任一核实失败 → Stop-and-replan**：要求 design 补齐/修正引用后重新进入 plan，不允许带着虚构领域规则进 implement。

### Step 2: Generate Implementation Plan

基于设计文档产出任务级实施计划：

1. 输入: 设计文档路径 (PLAN/YYYYMMDD_NN_xxx-design.md)
2. 计划保存到: PLAN/YYYYMMDD_NN_xxx-plan.md
3. 任务粒度: 2-5 分钟可完成
4. 按优先级分组: P0 → P1 → P2
5. DDL 脚本单独列在第一组
6. 后端顺序: 按 `{{config.stack.layer_order}}` 定义的层次（默认 DDL → 后端 → 前端）。Java/MyBatis 参考顺序：Domain → Mapper XML → Mapper Java → Service → ServiceImpl → Controller
7. 前端顺序: API 文件 → 列表页 → 弹窗组件 → 路由配置
8. 每个任务标注涉及文件路径（已在上一步验证）
9. 脚本路径: `{{config.paths.ddl_dir}}`（带 `{YYYYMMDD}` 模板替换为当日日期）
```

### Step 3: Dev-Flow Gate Verification

writing-plans 完成后，读取产出的实施计划，执行 dev-flow 专属校验：

1. **文件路径已验证**：所有引用路径在上一步确认过
2. **DDL 脚本幂等**：IF NOT EXISTS / ON CONFLICT
3. **任务依赖顺序正确**：按 `{{config.stack.layer_order}}` 定义的层次（Java/MyBatis 参考：DDL → Domain → Mapper → Service → Controller → Vue）
4. **粒度合理**：无超过 5 分钟的过大任务
5. **种子数据完整**：`{{config.permissions.menu_table}}` / 字典表 INSERT 已包含（如适用）

### Step 4: Update Flow State

- Phase 4 status: `completed`
- Record plan-doc path and total task count

### Step 5: Prompt User

```
实施计划已完成，建议下一步: /dev-flow:worktree
```

### Step 6: Capture Learning

Record to flow-state's learning section:
- File paths that failed anti-hallucination verification
- Dependency ordering mistakes discovered
- Task granularity issues (too large or too small)
- Missing DDL/migration considerations

Format: `| {date} | {learning} | {trigger} | {prevention} |`

## Gate Conditions

- Every referenced file path verified
- Every import path matches actual package structure
- DDL scripts are idempotent
- Task dependency order correct
- No task exceeds 5-minute granularity


