---
name: dev-flow:merge-verify
description: "worktree 合并回主工作区 + 编译验证（review/E2E 已移至合并后，由 Phase 09/10 承担）。Triggers: '/dev-flow:merge-verify', '合并验证', 'merge'. Merge: superpowers:finishing-a-development-branch v5.1.0 + dev-flow phase 08."
version: "2.2.1"
phase_index_ref: "phases/_index.yaml#08"
---

# Merge-Verify: 合并验证

> 合并自 superpowers:finishing-a-development-branch v5.1.0 + dev-flow phase 08

## 前置检查

- 验证 flow-state 中 Phase 07 (code-review) = completed
- 前置不满足 → 提示先做缺失阶段

## 项目配置

Read `.dev-flow/config.md`，缓存 config。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

## Part I: 完成开发分支（来自 superpowers:finishing-a-development-branch）

### Step 1: 验证测试

**合并前必须确认测试通过。**

```bash
# 运行项目的测试套件
npm test / cargo test / pytest / go test ./... / {{config.build.backend_full}}
```

**测试失败：**
```
测试失败（<N> 个）。合并前必须修复：

[显示失败]

测试通过前不能继续合并/PR。
```

停止。不进入 Step 2。

**测试通过：** 继续 Step 2。

### Step 2: 检测环境

**确定工作区状态，决定显示哪个菜单：**

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
```

| 状态 | 菜单 | 清理 |
|------|------|------|
| `GIT_DIR == GIT_COMMON`（正常仓库）| 标准 4 选项 | 无 worktree 需清理 |
| `GIT_DIR != GIT_COMMON`，named branch | 标准 4 选项 | 基于 Provenance（见 Step 6）|
| `GIT_DIR != GIT_COMMON`，detached HEAD | 精简 3 选项（无合并）| 不清理（外部管理）|

### Step 3: 确定基准分支

```bash
git merge-base HEAD main 2>/dev/null || git merge-base HEAD master 2>/dev/null
```

或询问："这个分支从 main 分出来的 — 正确吗？"

### Step 4: 呈现选项

**正常仓库和 named-branch worktree — 精确呈现这 4 个选项：**

```
实现完成。你想做什么？

1. 本地合并到 <base-branch>
2. Push 并创建 Pull Request
3. 保持现状（之后处理）
4. 丢弃这项工作

选哪个？
```

**Detached HEAD — 精确呈现这 3 个选项：**

```
实现完成。你在 detached HEAD（外部管理工作区）。

1. Push 为新分支并创建 Pull Request
2. 保持现状（之后处理）
3. 丢弃这项工作

选哪个？
```

**不附加解释** — 保持选项简洁。

### Step 5: 执行选择

#### 选项 1: 本地合并

```bash
# 获取主仓库根（CWD 安全）
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"

# 先合并 — 确认成功后再删除任何东西
git checkout <base-branch>
git pull
git merge <feature-branch>
```

**如果合并产生冲突：**

1. 列出冲突文件：`git diff --name-only --diff-filter=U`
2. **暂停，不自动处理冲突** — 输出冲突文件清单，等待用户手动解决
3. 用户解决后，执行：

```bash
git add -A
git commit  # 完成合并提交
```

4. 继续后续验证步骤

**不自动 merge、不自动选 theirs/ours、不跳过冲突文件。**

**合并无冲突时，继续：**

```bash
# 在合并结果上验证测试
<test command>

# 只有合并成功后：清理 worktree（Step 6），然后删分支
git branch -d <feature-branch>
```

#### 选项 2: Push 并创建 PR

```bash
# Push 分支
git push -u origin <feature-branch>

# 创建 PR
gh pr create --title "<title>" --body "$(cat <<'EOF'
## Summary
<2-3 bullets of what changed>

## Test Plan
- [ ] <verification steps>
EOF
)"
```

**不清理 worktree** — 用户需要它来迭代 PR 反馈。

#### 选项 3: 保持现状

报告： "保持分支 <name>。Worktree 保留在 <path>。"

**不清理 worktree。**

#### 选项 4: 丢弃

**必须先确认：**
```
这将永久删除：
- 分支 <name>
- 所有 commits: <commit-list>
- Worktree at <path>

输入 'discard' 确认。
```

等待精确确认。

如果确认：
```bash
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"
```

然后：清理 worktree（Step 6），然后强制删分支：
```bash
git branch -D <feature-branch>
```

### Step 6: 清理工作区

**仅选项 1 和 4 触发。** 选项 2 和 3 始终保留 worktree。

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
WORKTREE_PATH=$(git rev-parse --show-toplevel)
```

**如果 `GIT_DIR == GIT_COMMON`：** 正常仓库，无 worktree 需清理。完成。

**如果 worktree 路径在 `.worktrees/`、`worktrees/` 或 `~/.config/dev-flow/worktrees/` 下：**
Dev-flow 创建的 worktree → 我们负责清理。

```bash
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"
git worktree remove "$WORKTREE_PATH"
git worktree prune  # 自愈：清理任何过时的注册
```

**否则：** 宿主环境（harness）拥有这个工作区。不要删除它。如果你的平台有 workspace-exit 工具，用它。否则，保持工作区原样。

### Quick Reference

| 选项 | 合并 | Push | 保留 Worktree | 清理分支 |
|------|------|------|--------------|---------|
| 1. 本地合并 | yes | - | - | yes |
| 2. 创建 PR | - | yes | yes | - |
| 3. 保持现状 | - | - | yes | - |
| 4. 丢弃 | - | - | - | yes（强制）|

### 常见错误

| 错误 | 问题 | 修复 |
|------|------|------|
| 跳过测试验证 | 合并了坏代码，创建了失败的 PR | 总是在提供选项前验证测试 |
| 开放式提问 | "接下来做什么？" 含糊 | 精确呈现 4 选项菜单（或 detached HEAD 3 选项）|
| 选项 2 时清理 worktree | 删除了用户迭代 PR 需要的 worktree | 仅选项 1 和 4 清理 |
| 删分支前没删 worktree | `git branch -d` 失败因为 worktree 还引用分支 | 先合并，删除 worktree，然后删分支 |
| 在 worktree 内执行 remove | 命令静默失败 | 总是 `cd` 到主仓库根再 `git worktree remove` |
| 清理 harness 拥有的 worktree | 删除 harness 创建的 worktree 导致 phantom state | 只清理 `.worktrees/` / `worktrees/` / `~/.config/dev-flow/worktrees/` 下的 |
| 丢弃时无确认 | 意外删除工作 | 要求输入 "discard" 确认 |
| 合并冲突时自动处理 | 选错 theirs/ours 导致代码丢失 | 暂停，列出冲突文件，等待用户手动解决 |

### Red Flags

**绝不：**
- 测试失败时继续
- 合并前不在结果上验证测试
- 不确认就删除工作
- 未明确请求时 force-push
- 合并成功确认前删除 worktree
- 清理不是你创建的 worktree（provenance check）
- 在 worktree 内部执行 `git worktree remove`

**必须：**
- 提供选项前验证测试
- 呈现菜单前检测环境
- 精确呈现 4 选项（或 detached HEAD 3 选项）
- 选项 4 要求输入确认
- 仅选项 1 和 4 清理 worktree
- 在主仓库根执行 `cd` 后再 `worktree remove`
- 删除后运行 `git worktree prune`

## Part II: Dev-Flow 合并验证执行

### 执行步骤

Read `{skill_base}/phases/08-merge-verify.md`，按指令执行：

1. **Merge** — 读取 flow-state 中 `preset` 字段：有 preset（编排模式）→ 直接执行 Part I Step 5 选项 1（本地合并），不弹出选项菜单；无 preset（单阶段调用）→ 执行 Part I Step 4 呈现选项菜单
2. **Compile Verify** — 主工作区编译验证（失败 → Stop-and-replan，不继续）
3. **Deploy Readiness Check** — diff 含部署/配置/迁移变更时做 devops 视角轻量核查（非完整 review panel，详见 `phases/08-merge-verify.md` Step 1.3）
4. **List Changed Files** — 展示合并变更
5. **Cleanup** — 清理 worktree flow-state 指针（`scripts/dev_flow_state.py cleanup-worktree-link`）
6. **Update Flow State** — Phase 08 → completed
7. **Capture Learning** — 记录合并经验

> v2.3.0：本阶段不再做 Post-Merge Code Review 与 Post-Merge E2E（它们已下沉到 Phase 09 e2e / Phase 10 verify，在合并后的准生产代码上执行）。

### 平台适配

| 平台 | Worktree 操作 | Agent 调用 | 用户提问 |
|------|-------------|-----------|----------|
| Claude Code | `ExitWorktree` | `Agent()` | `AskUserQuestion` |
| Codex | `cd` + `git worktree remove` | `spawn_agent()` | 直接输出等待回复 |
| 其他 | git 命令 | 串行 | 直接输出等待回复 |

### 完成动作

Read `{skill_base}/phases/_common.md §update-flow-state`
Read `{skill_base}/phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:commit`
