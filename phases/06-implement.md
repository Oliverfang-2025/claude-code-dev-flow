# Phase 06 — Implementation

> Trigger: `/dev-flow:implement` or automatic after worktree setup.

## Objective

Execute all code changes from the implementation plan in the correct order, with compile verification after each module.

## Upstream Dependency

- **executing-plans** skill — 提供计划执行方法论（加载计划、逐任务执行、验证检查点）
- 更新策略：运行时调用，上游更新自动生效，无需同步

## Pre-conditions

- Phase 4 (plan) completed
- Phase 5 (worktree) completed

## Step-by-Step Instructions

### Step 0: Load Learning Context

Read `state/learnings.md` from the dev-flow skill directory. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 1: Invoke executing-plans Skill

**调用上游 skill**，传入计划路径和 dev-flow 定制要求：

```
Skill("executing-plans")，附加以下约束：
1. 计划文件: PLAN/YYYYMMDD_NN_xxx-plan.md
2. 同时加载设计文档作为上下文: PLAN/YYYYMMDD_NN_xxx-design.md
3. 编译验证使用: mvn clean install -DskipTests（CLAUDE.md 强制）
4. 编译前必须先 kill 旧 Java 进程（CLAUDE.md 强制）
5. 编译失败时: Stop-and-replan，不硬推
6. DDL 脚本优先执行，在本地 DB 验证
7. 后端顺序: Domain → Mapper XML → Mapper Java → Service → ServiceImpl → Controller
8. 前端顺序: API 文件 → 列表页 → 弹窗组件 → 路由配置
```

### Step 2: Dev-Flow Post-Implementation Gate

executing-plans 完成后，执行 dev-flow 专属验证：

1. **全量编译通过**：`mvn clean install -DskipTests` 零错误
2. **DDL 脚本已执行**：本地 DB 表已创建
3. **无占位代码**：无 TODO / FIXME / stub 实现
4. **所有任务已完成**：plan 中无未勾选的任务

### Step 3: Update Flow State

- Phase 6 status: `completed`
- Record total tasks executed, any issues resolved

### Step 4: Auto-Trigger Phase 07

After implementation completes successfully, **automatically proceed to Phase 07 (code-review)**.

### Step 5: Capture Learning

Record to flow-state's learning section:
- Compile errors and their root causes
- Import path corrections
- MyBatis mapping issues
- Code pattern discoveries (new patterns or anti-patterns)
- Business logic bugs found during implementation

Format: `| {date} | {learning} | {trigger} | {prevention} |`

## Error Handling

| Condition | Action |
|-----------|--------|
| Compile failure | Stop-and-replan. Fix root cause. Do NOT push through. |
| Anti-hallucination miss | Re-verify path. Fix or create as needed. |
| Import error | Check actual package structure. Fix import. |
