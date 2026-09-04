# Phase 08 — Merge Verify

> Trigger: `/dev-flow:merge-verify` or automatic after code review passes (standard / full preset).

## Objective

把 worktree 分支合并回主工作区并做编译验证；`git diff` 含部署 / 配置 / 迁移变更时追加一次 **devops 视角的部署可达性轻量核查**。本阶段**只做合并 + 编译 + 部署核查**，不再重跑 code review 和 E2E——它们现在排在合并之后（Phase 09 e2e / Phase 10 verify），在合并后的准生产代码上执行，避免 worktree 与主工作区双重跑的开销。

> 与 Phase 07 (WT 内 code-review) 衔接；合并后的 E2E / 业务验证由 Phase 09 / 10 承担。本阶段如遇合并冲突或编译失败，暂停处理。

## Upstream Dependencies（自包含，v2.0）

分支合并方法论已内嵌于子 skill `dev-flow:merge-verify`。

## Pre-conditions

- Phase 07 (code-review) passed in worktree

## Process Overview

```
Step 1: Merge worktree → main workspace
  1.1 本地合并
  1.2 Compile verify in main workspace
  1.3 部署可达性核查（devops 视角，diff 含部署/配置/迁移变更时）
Step 2: List changed files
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

> 收尾硬规则（v3.2 起，先于一切清理动作声明）：
> 1. **路径先捕获**：worktree 路径在任何变更目录的操作**之前**用 `git rev-parse --show-toplevel` 记录，事后重算可能已经失配，导致溯源清理静默失效
> 2. **先合并 → 在合并结果上编译/测试全绿 → 才允许删 worktree 和分支**（顺序不可倒置；合并结果红了 → 保留现场调查，未 push 前本地都可恢复）
> 3. **worktree remove 被拒绝时绝不 `--force`**：说明树里有 modified/untracked 内容，`git status --porcelain -uall` 列出只存在于该 worktree 的文件，三选一（commit 进分支 / 挪到主仓 / 明确放弃）
> 4. **discard 只走显式请求**：需用户明说并逐字输入 `discard` 才执行破坏性清理；菜单里不摆"丢弃"选项（在 Merge 旁边推销销毁是诱导）
> 5. **只清 dev-flow 自建的** `.worktrees/`/`worktrees/` 目录；其他 worktree 归宿主环境，不动

#### 1.1 本地合并

1. 确认 merge base: `git merge-base feature/branch main`
2. 合并 worktree 分支到目标分支: `git merge feature/branch`
3. **合并冲突 → 按五步法解决（v3.2 起，替换"暂停转人工"）**：
   - ① 读 `git status` 确认冲突文件集
   - ② **为每个冲突找一手意图**：读双方的 commit message / PR 描述 / 需求池 REQ，理解每方变更原本要干什么（不看意图就改 = 猜）
   - ③ 逐 hunk 解决：**尽量保留双方意图**；确实不可兼容时按本次 merge 声明的目标选边，并把 trade-off 记进 flow-state 裁决段；**禁止发明双方都没有的新行为**
   - ④ 发现并运行项目自动检查（编译 → 测试 → lint 顺序）修复合并破坏
   - ⑤ 完成合并；**永不 `git merge --abort`**（abort 会把已完成的理解全部丢掉；真走投无路 → 停下问用户）
   - 五步失败（同一冲突第 3 轮仍无法判定意图）→ 停下转人工，附上已查到的一手意图摘要

#### 1.2 Compile Verify

```bash
# Kill old build process first
{{config.platform.process_list}} && {{config.platform.process_kill}}

{{config.build.backend_full}}
```

编译失败 → Stop-and-replan，不继续。

#### 1.3 部署可达性核查（devops 视角）

> 合并后的代码"能编译"不等于"能部署"。本步对合并结果做一次 devops 视角的**轻量核查**，**不开并行 review panel**（完整审查已在 Phase 07 完成），只针对部署维度查漏。

**触发条件**：`git diff {merge_base}...HEAD` 含部署 / 配置 / 环境 / CI / Dockerfile / migration 脚本相关变更时执行；无相关变更 → 跳过并在 flow-state 记录"无部署相关变更，跳过 devops 核查"。

**核查清单**（参照 `prompts/review-devops.md` 部署维度，聚焦"合并后能否部署"）：

| 核查项 | 通过标准 |
|--------|----------|
| 配置完整性 | 新增配置项已在目标环境就绪；无遗漏的环境变量 / 密钥引用 |
| 依赖就绪 | 新引入的中间件 / 服务 / 模型（`ai.enabled` 时含推理服务）在部署环境可用 |
| DDL 迁移安全 | 合并后的 migration 可在线执行、不锁大表；有回滚路径 |
| 部署步骤可执行 | 构建产物 / 镜像 / 启动顺序在合并后仍成立 |
| 监控埋点 | 新增功能的关键路径有日志 / 指标 |

发现问题 → 记录为 Important，提示在 Phase 09 e2e 前修复或确认可接受；**不阻塞合并本身**（合并已完成）。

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
Merge conflict → five-step resolution (see Step 1.1)；3 轮失败才转人工
Compile failure → Stop-and-replan（修复后重试合并/编译）
stale in_progress → generate RESUME.md, rerun merge + compile evidence for the current Phase
```

## Gate Conditions

- Merge completed without unresolved conflicts
- Compilation passes in main workspace
- 部署可达性核查已执行，或已记录跳过原因（diff 无部署 / 配置 / 迁移变更时）

## Preset Routing

| Preset | 是否跑本 Phase |
|--------|--------------|
| quick (S 级) | ❌ 跳过（quick 不走合并验证） |
| standard (M 级) | ✅ 必跑 |
| full (L 级) | ✅ 必跑 |
