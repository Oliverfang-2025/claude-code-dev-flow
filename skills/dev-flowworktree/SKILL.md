---
name: dev-flow:worktree
description: "创建隔离git worktree + 环境初始化。Triggers: '/dev-flow:worktree', '建 worktree', '隔离开发'. Merge: superpowers:using-git-worktrees v5.1.0 + dev-flow phase 05."
version: "2.0.0"
---

# Worktree: 隔离开发环境

> 合并自 superpowers:using-git-worktrees v5.1.0 + dev-flow phase 05

## 前置检查

- 验证 flow-state 中 Phase 04 (plan) = completed
- 前置不满足 → 提示先做 plan / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## Part I: Using Git Worktrees（来自 superpowers:using-git-worktrees）

### 创建原则

1. **总是用 worktree 隔离开发**：不直接在 main 分支上工作
2. **分支命名**：`feature/{YYYYMMDD}-{short-description}`
3. **目录位置**：`{{config.paths.worktree_root}}{branch-name}`
4. **安全检查**：未提交的变更先 stash 或提交

### 环境检测

运行只读 git 命令检测当前环境：

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

- 正常仓库 → 创建 worktree
- 已在 linked worktree → 跳过创建，直接环境初始化
- 沙箱 / detached HEAD → handoff 模式

## Part II: Dev-Flow 环境初始化（dev-flow 增量）

### 执行步骤

Read `phases/05-worktree.md`，按指令执行：

1. **Environment Detection** — Step 0 检测当前环境
2. **Generate Branch Name** — 从实施计划提取描述
3. **Create Worktree** — Claude Code: EnterWorktree; 其他: git worktree add
4. **Environment Setup** — kill 旧进程 + npm/mvn install + 编译验证
5. **Update Flow State** — Phase 05 → completed
6. **Capture Learning** — 记录 worktree 经验

### 平台适配

| 平台 | Worktree 创建 | 环境初始化 |
|------|-------------|-----------|
| Claude Code | `EnterWorktree` | Bash 命令 |
| Codex | `git worktree add` | Bash 命令 |
| Gemini CLI | `git worktree add` | Bash 命令 |
| Copilot/Cursor | `git worktree add` | Bash 命令 |

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:implement`
