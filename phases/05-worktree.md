# Phase 05 — Worktree Setup

> Trigger: `/dev-flow:worktree` or automatic after implementation plan.

## Objective

Create an isolated git worktree for development, set up the environment, and switch the session into it.

## Upstream Dependency

- **using-git-worktrees** skill — 提供 worktree 创建方法论
- 更新策略：运行时调用，上游更新自动生效，无需同步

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

**调用上游 skill**，传入分支名和项目约定：

```
Skill("using-git-worktrees")，附加以下约束：
1. 分支名: feature/{YYYYMMDD}-{short-description}
2. 目录: ../yxjs-cim01-wt/{branch-name}（遵循 CLAUDE.md 约定）
3. 使用 EnterWorktree 工具创建
```

### Step 3: Environment Setup

**after worktree 创建成功后**：

1. **Kill old Java process**（CLAUDE.md 强制规则）：
   ```bash
   tasklist //FI "IMAGENAME eq java.exe"
   # If found: taskkill //F //PID <pid>
   ```

2. **Frontend dependencies**：
   ```bash
   cd ktg-mes-ui && npm install
   ```

3. **Backend verification**（CLAUDE.md 强制用 clean install）：
   ```bash
   mvn clean install -DskipTests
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
