---
name: dev-flow:worktree
description: "创建隔离git worktree + 环境初始化。Triggers: '/dev-flow:worktree', '建 worktree', '隔离开发'. Merge: superpowers:using-git-worktrees v5.1.0 + dev-flow phase 05."
version: "3.1.0"
phase_index_ref: "phases/_index.yaml#05"
---

# Worktree: 隔离开发环境

> 合并自 superpowers:using-git-worktrees v5.1.0 + dev-flow phase 05

## 前置检查

- 验证 flow-state 中 Phase 04 (plan) = completed
- 前置不满足 → 提示先做 plan / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

## Part I: Worktree 管理（来自 superpowers:using-git-worktrees）

### 核心原则

- 先检测已有隔离 → 再用原生工具 → 最后 git fallback
- 永远不要和 harness 对着干

### Step 0: 检测已有隔离

**创建任何东西之前，先检查是否已在隔离工作区。**

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

**Submodule 检测：** `GIT_DIR != GIT_COMMON` 在 git submodule 内也为 true。在得出 "已在 worktree" 结论前，验证不是 submodule：

```bash
# 如果返回路径，你在 submodule 中，不是 worktree — 当正常仓库处理
git rev-parse --show-superproject-working-tree 2>/dev/null
```

**如果 `GIT_DIR != GIT_COMMON`（且不是 submodule）：** 已在 linked worktree。跳到 Step 3（环境初始化）。不要再创建 worktree。

报告分支状态：
- 在分支上： "已在隔离工作区 `<path>`，分支 `<name>`。"
- Detached HEAD： "已在隔离工作区 `<path>`（detached HEAD，外部管理）。完成时需创建分支。"

**如果 `GIT_DIR == GIT_COMMON`（或在 submodule 中）：** 正常仓库 checkout。

用户已在指令中声明 worktree 偏好吗？如果没有，询问同意：
> "要我设置隔离 worktree 吗？它保护你的当前分支不受变更影响。"

尊重已声明的偏好，不问。用户拒绝 → 原地工作，跳到 Step 3。

### Step 1: 创建隔离工作区

#### 1a. 原生工具（优先）

你有办法创建 worktree 吗？可能是 `EnterWorktree`、`WorktreeCreate`、`/worktree` 命令或 `--worktree` 标志。如果有，用它，跳到 Step 3。

原生工具自动处理目录放置、分支创建和清理。在有原生工具时用 `git worktree add` 会创建 harness 看不到的 phantom state。

只有没有原生 worktree 工具时才进入 1b。

#### 1b. Git Worktree Fallback（仅在没有原生工具时）

**目录选择优先级**（用户显式偏好 > 文件系统现状）：

1. **检查指令中的声明偏好** — 用户已指定则直接使用
2. **检查项目本地目录：**
   ```bash
   ls -d .worktrees 2>/dev/null     # 优先（隐藏）
   ls -d worktrees 2>/dev/null      # 备选
   ```
   找到则使用。都存在则 `.worktrees` 优先。
3. **检查全局目录：**
   ```bash
   project=$(basename "$(git rev-parse --show-toplevel)")
   ls -d ~/.config/dev-flow/worktrees/$project 2>/dev/null
   ```
   找到则使用（向后兼容）。
4. **无其他指导时默认 `.worktrees/`**（项目根）

**安全验证（项目本地目录必须执行）：**

```bash
git check-ignore -q .worktrees 2>/dev/null || git check-ignore -q worktrees 2>/dev/null
```

**如果未忽略：** 添加到 .gitignore，提交变更，然后继续。

**为什么关键：** 防止意外提交 worktree 内容到仓库。

全局目录（`~/.config/dev-flow/worktrees/`）无需验证。

**创建：**

```bash
project=$(basename "$(git rev-parse --show-toplevel)")
git worktree add "$path" -b "$BRANCH_NAME"
cd "$path"
```

**沙箱 fallback：** 如果 `git worktree add` 因权限错误失败（沙箱拒绝），告知用户沙箱阻止了 worktree 创建，在当前目录工作。然后原地运行设置和基线测试。

### Step 3: 项目设置

自动检测并运行：

```bash
# Node.js
if [ -f package.json ]; then npm install; fi
# Rust
if [ -f Cargo.toml ]; then cargo build; fi
# Python
if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
if [ -f pyproject.toml ]; then poetry install; fi
# Go
if [ -f go.mod ]; then go mod download; fi
# Dev-flow config
# {{config.build.frontend_install}}
```

### Step 4: 验证干净基线

运行测试确保工作区干净启动：

```bash
# 使用项目对应的命令
npm test / cargo test / pytest / go test ./... / {{config.build.backend_full}}
```

**测试失败：** 报告失败，询问是否继续。
**测试通过：** 报告就绪。

### Quick Reference

| 场景 | 动作 |
|------|------|
| 已在 linked worktree | 跳过创建 (Step 0) |
| 在 submodule | 当正常仓库处理 (Step 0 检测) |
| 有原生 worktree 工具 | 用它 (Step 1a) |
| 无原生工具 | Git worktree fallback (Step 1b) |
| `.worktrees/` 存在 | 用它（确认已 ignore） |
| `worktrees/` 存在 | 用它（确认已 ignore） |
| 两者都存在 | 用 `.worktrees/` |
| 都不存在 | 检查指令文件，然后默认 `.worktrees/` |
| 全局路径存在 | 用它（向后兼容） |
| 目录未 ignore | 添加 .gitignore + commit |
| 创建时权限错误 | 沙箱 fallback，原地工作 |
| 基线测试失败 | 报告失败 + 询问 |

### 常见错误

| 错误 | 问题 | 修复 |
|------|------|------|
| 和 harness 对着干 | 有原生工具时用 git worktree add | Step 0 检测已有隔离。Step 1a 优先原生工具 |
| 跳过检测 | 在已有 worktree 内创建嵌套 worktree | 总是先运行 Step 0 |
| 跳过 ignore 验证 | worktree 内容被 git 跟踪 | 总是用 `git check-ignore` |
| 假设目录位置 | 不一致，违反项目规范 | 遵循优先级：existing > global > instruction > default |
| 基线测试失败仍继续 | 无法区分新 bug 和已有问题 | 报告失败，获得明确许可 |

### Red Flags

**绝不：**
- Step 0 检测到已有隔离时还创建 worktree
- 有原生工具时用 `git worktree add`（这是 #1 错误）
- 跳过 Step 1a 直接进入 Step 1b
- 创建 worktree 不验证 ignore（项目本地）
- 跳过基线测试验证
- 测试失败不问就继续

**必须：**
- 先运行 Step 0 检测
- 原生工具优先于 git fallback
- 遵循目录优先级
- 项目本地目录验证 ignore
- 自动检测并运行项目设置
- 验证干净测试基线

## Part II: Dev-Flow 环境初始化

### 执行步骤

Read `{skill_base}/phases/05-worktree.md`，按指令执行：

1. **Environment Detection** — Step 0 检测当前环境
2. **Generate Branch Name** — 从实施计划提取描述
3. **Create Worktree** — Claude Code: EnterWorktree; 其他: git worktree add
4. **Write Session Links** — 调用 `scripts/dev_flow_state.py link-worktree` 写主仓库 `.worktrees/{branch}.flow-link` 和 worktree `.dev-flow-session.link`
5. **Environment Setup** — kill 旧进程 + npm/mvn install + 编译验证
6. **Update Flow State** — Phase 05 → completed；worktree 内更新必须经 `.dev-flow-session.link` 写回主仓库 flow-state
7. **Capture Learning** — 记录 worktree 经验

### 平台适配

| 平台 | Worktree 创建 | 环境初始化 |
|------|-------------|-----------|
| Claude Code | `EnterWorktree` | Bash 命令 |
| Codex | `git worktree add` | Bash 命令 |
| Gemini CLI | `git worktree add` | Bash 命令 |
| Copilot/Cursor | `git worktree add` | Bash 命令 |

### 完成动作

Read `{skill_base}/phases/_common.md §update-flow-state`
Read `{skill_base}/phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:implement`
