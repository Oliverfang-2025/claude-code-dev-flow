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
Merge conflict → pause for manual resolution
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
