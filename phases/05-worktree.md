# Phase 05 — Worktree Setup

> Trigger: `/dev-flow:worktree` or automatic after implementation plan.

## Objective

Create an isolated git worktree for development, set up the environment, and switch the session into it.

## Pre-conditions

- Phase 4 (plan) completed

## Step-by-Step Instructions

### Step 0: 环境检测

运行以下三条只读 git 命令检测当前环境：

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

| 条件 | 含义 | 行为 |
|------|------|------|
| `GIT_DIR == GIT_COMMON` && `BRANCH` 存在 | 正常仓库 | 继续 Step 1 创建 worktree |
| `GIT_DIR != GIT_COMMON` && `BRANCH` 存在 | 已在 linked worktree | 跳过创建，直接 Step 3 环境初始化 |
| `GIT_DIR != GIT_COMMON` && `BRANCH` 为空 | Codex App 沙箱 / detached HEAD | 跳过创建，handoff 模式，环境初始化后报告 |
| `GIT_DIR == GIT_COMMON` && `BRANCH` 为空 | 异常 detached HEAD | 创建 worktree，发出警告 |

### Step 0b: Load Learning Context
> 详见 `phases/_common.md §load-learning`

Read `.dev-flow/learnings.md` from the project root. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 1: Generate Branch Name

1. Read the implementation plan to extract feature description
2. Generate branch name: `feature/{YYYYMMDD}-{short-description}`
   - kebab-case, max 40 characters
   - Example: `feature/20260424-inventory-report-export`


### Step 2: Create Worktree

1. 分支名: feature/{YYYYMMDD}-{short-description}
2. 目录: `{{config.paths.worktree_root}}{branch-name}`
3. 创建 worktree：
   - Claude Code: 使用 `EnterWorktree` 工具
   - Codex: 使用 `git worktree add -b {branch} {path} && cd {path}`
4. 如果创建失败 → 降级为当前目录开发 + 警告
5. 创建成功后写双向指针：
   ```bash
   python scripts/dev_flow_state.py link-worktree \
     --primary-repo-root {primary_repo_root} \
     --worktree-root {worktree_path} \
     --branch {branch_name} \
     --flow-state {flow_state_abs_path}
   ```
   - 主仓库：`.worktrees/{branch}.flow-link` → flow-state 绝对路径
   - worktree：`.dev-flow-session.link` → 主仓库绝对路径
   - 后续在 worktree 内调用 `dev_flow_state.py update-phase` 时，会先读 `.dev-flow-session.link` 并写回主仓库 flow-state；旧 flow-state 无指针时继续走 `PLAN/` 兼容逻辑

### Step 3: Environment Setup

**after worktree 创建成功后**：

0. **Config preflight**：先运行 `scripts/dev_flow_doctor.py --config .dev-flow/config.md`。doctor 失败时停止；尤其要在执行 `config.build.*` 前确认所有 `cd <dir> && ...` 的目标目录存在。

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
- `.worktrees/{branch}.flow-link` and `.dev-flow-session.link` paths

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
| Maven build fails | Do NOT proceed until fixed. **询问用户**：1) 修复后重试 2) 删除 worktree 并放弃 3) 保留破损 worktree 手动处理 |
| EnterWorktree fails | Fall back to `git worktree add` |
| npm/Maven 失败后 worktree 破损 | 用户选择删除时：`cd {主仓库} && git worktree remove {worktree路径} && git branch -d {分支名}`。确认删除成功后标记 Phase 05 = failed |
| stale `in_progress` | 生成 `RESUME.md`，重新验证 worktree/link/env setup 后再继续；不要跳过环境初始化验证 |


