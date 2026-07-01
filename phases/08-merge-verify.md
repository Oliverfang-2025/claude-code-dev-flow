# Phase 08 — Merge Verify

> Trigger: `/dev-flow:merge-verify` or automatic after code review passes (standard / full preset).

## Objective

把 worktree 分支合并回主工作区并做编译验证。本阶段**只做合并 + 编译**，不再重跑 code review 和 E2E——它们现在排在合并之后（Phase 09 e2e / Phase 10 verify），在合并后的准生产代码上执行，避免 worktree 与主工作区双重跑的开销。

> 与 Phase 07 (WT 内 code-review) 衔接；合并后的 E2E / 业务验证由 Phase 09 / 10 承担。本阶段如遇合并冲突或编译失败，暂停处理。

## Upstream Dependencies（自包含，v2.0）

分支合并方法论已内嵌于子 skill `dev-flow:merge-verify`。

## Pre-conditions

- Phase 07 (code-review) passed in worktree

## Process Overview

```
Step 1: Merge worktree → main workspace
Step 2: Compile verify in main workspace
Step 3: List changed files
Step 4: Update flow state
Step 5: Cleanup worktree flow link
Step 6: Prompt user
Step 7: Capture learning
```

## Step-by-Step Instructions

### Step 0: Load Learning Context

Read `.dev-flow/learnings.md` from the project root. Extract learnings relevant to this phase:
- Known merge conflict patterns
- Historical compile regressions after merge

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 1: Merge

#### 1.1 本地合并

1. 确认 merge base: `git merge-base feature/branch main`
2. 合并 worktree 分支到目标分支: `git merge feature/branch`
3. 合并冲突时暂停等待手动解决

#### 1.2 Compile Verify

```bash
# Kill old build process first
{{config.platform.process_list}} && {{config.platform.process_kill}}

{{config.build.backend_full}}
```

编译失败 → Stop-and-replan，不继续。

### Step 2: List Changed Files

Present merged changes to user for confirmation:

```bash
git diff --name-status {merge_base}...HEAD
```

### Step 3: Update Flow State

- Phase 8 status: `completed`
- Record merge result（合并 SHA、冲突解决情况、编译结果）

### Step 4: Cleanup Worktree Flow Link

清理主仓库中的 worktree flow-state 指针，避免后续同名分支误写旧状态：

```bash
python scripts/dev_flow_state.py cleanup-worktree-link \
  --primary-repo-root {primary_repo_root} \
  --branch {branch_name}
```

### Step 5: Prompt User

```
合并验证完成（合并 + 编译通过），建议下一步: /dev-flow:e2e
```

### Step 6: Capture Learning

Record to flow-state's learning section:
- Merge conflict patterns
- Compile regressions found after merge

Format: `| {date} | {category} | {issue} | {round} | {prevention} |`

## Error Handling Flow

```
Merge conflict → pause for manual resolution
Compile failure → Stop-and-replan（修复后重试合并/编译）
stale in_progress → generate RESUME.md, rerun merge + compile evidence for the current Phase
```

## Gate Conditions

- Merge completed without unresolved conflicts
- Compilation passes in main workspace

## Preset Routing

| Preset | 是否跑本 Phase |
|--------|--------------|
| quick (S 级) | ❌ 跳过（quick 不走合并验证） |
| standard (M 级) | ✅ 必跑 |
| full (L 级) | ✅ 必跑 |
