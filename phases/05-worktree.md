# Phase 05 — Worktree Setup

> Trigger: `/dev-flow:worktree` or automatic after implementation plan.

## Objective

Create an isolated git worktree for development, set up the environment, and switch the session into it.

## Pre-conditions

- Phase 4 (plan) completed

## Step-by-Step Instructions

### Step 0: Load Learning Context

Read `state/learnings.md` from the dev-flow skill directory. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 1: Generate Branch Name

1. Read the implementation plan to extract feature description
2. Generate branch name: `feature/{YYYYMMDD}-{short-description}`
   - kebab-case, max 40 characters
   - Example: `feature/20260424-wafer-warehouse-receipt`

### Step 2: Invoke using-git-worktrees Skill

### Step 2: Create Worktree

1. 分支名: feature/{YYYYMMDD}-{short-description}
2. 目录: `{{config.paths.worktree_root}}{branch-name}`
3. 使用 `EnterWorktree` 工具创建，切换到新 worktree

### Step 3: Environment Setup

**after worktree 创建成功后**：

1. **Kill old build process**（清理可能锁定构建产物的进程）：
   ```bash
   {{config.platform.process_list}}
   # If found: {{config.platform.process_kill}}
   ```

2. **Frontend dependencies**：
   ```bash
   {{config.build.frontend_install}}
   ```

3. **Backend verification**（强制全量 clean+install 而非增量编译）：
   ```bash
   {{config.build.backend_full}}
   ```

4. **Verify compilation succeeds** — if fails, do NOT proceed

### Step 4: Record Worktree Path in Flow-State

Update flow-state:
- branch name
- worktree directory path
- environment setup status

### Step 5: Update Flow State

- Phase 5 status: `completed`

### Step 6: Prompt User

```
Worktree 已创建并切换，建议下一步: /dev-flow:implement
```

### Step 7: Capture Learning

Record to flow-state's learning section:
- Worktree creation issues
- Environment setup failures (npm, maven)
- Port conflicts
- Branch naming collisions

Format: `| {date} | {learning} | {trigger} | {prevention} |`

## Error Handling

| Condition | Action |
|-----------|--------|
| Branch name exists | Append `-v2`, `-v3` |
| npm install fails | `npm cache clean --force && npm install` |
| Maven build fails | Do NOT proceed until fixed |
| EnterWorktree fails | Fall back to `git worktree add` |
