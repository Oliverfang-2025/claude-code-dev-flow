# Phase 04 — Implementation Plan

> Trigger: `/dev-flow:plan` or automatic after test document generation.

## Objective

Generate a detailed implementation plan with task-level granularity, verified file references, dependency ordering, and DDL script paths.

## Upstream Dependency

- **writing-plans** skill — 提供计划编写方法论（bite-sized task、TDD 步骤、plan review loop）
- 更新策略：运行时调用，上游更新自动生效，无需同步

## Pre-conditions

- Phase 1 (design) completed
- Phase 2 (review) completed
- Phase 3 (test-doc) completed

## Step-by-Step Instructions

### Step 0: Load Learning Context

Read `state/learnings.md` from the dev-flow skill directory. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 1: Anti-Hallucination Verification

**Before invoking the plan skill, verify all file references from the design doc:**

1. **File existence** — `Glob` each file path:
   ```
   Glob: ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/**/*.java
   Glob: ktg-mes-ui/src/views/{module}/**/*.vue
   Glob: ktg-mes/ktg-mes/src/main/resources/mapper/{module}/**/*.xml
   ```

2. **Import paths** — `Read` files to confirm actual package structure

3. **Callers** — `Grep` to find all callers of modified classes

4. **New file parent dirs** — confirm parent directory exists

**If any verification fails: Stop-and-replan.**

### Step 2: Invoke writing-plans Skill

**调用上游 skill**，传入设计文档和 dev-flow 的定制要求：

```
Skill("writing-plans")，附加以下约束：
1. 输入: 设计文档路径 (PLAN/YYYYMMDD_NN_xxx-design.md)
2. 计划保存到: PLAN/YYYYMMDD_NN_xxx-plan.md
3. 任务粒度: 2-5 分钟可完成
4. 按优先级分组: P0 → P1 → P2
5. DDL 脚本单独列在第一组
6. 后端顺序: Domain → Mapper XML → Mapper Java → Service → ServiceImpl → Controller
7. 前端顺序: API 文件 → 列表页 → 弹窗组件 → 路由配置
8. 每个任务标注涉及文件路径（已在上一步验证）
9. 脚本路径: ktg-mes/sql/upgrade/YYYYMMDD/
```

### Step 3: Dev-Flow Gate Verification

writing-plans 完成后，读取产出的实施计划，执行 dev-flow 专属校验：

1. **文件路径已验证**：所有引用路径在上一步确认过
2. **DDL 脚本幂等**：IF NOT EXISTS / ON CONFLICT
3. **任务依赖顺序正确**：DDL → Domain → Mapper → Service → Controller → Vue
4. **粒度合理**：无超过 5 分钟的过大任务
5. **种子数据完整**：sys_menu / sys_dict 已包含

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
