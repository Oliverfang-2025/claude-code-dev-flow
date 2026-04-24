# Phase 09 — Merge & Verify

> Trigger: `/dev-flow:merge-verify` or automatic after E2E testing completes.

## Objective

Merge the worktree branch back to the main workspace and perform 2 rounds of code review + E2E testing to ensure integration quality.

## Upstream Dependencies

- **finishing-a-development-branch** skill — 提供分支合并方法论
- **requesting-code-review** skill — 提供 code review 发起方法论
- **e2e-test** skill — 提供 E2E 测试执行方法论
- 更新策略：运行时调用，上游更新自动生效，无需同步

## Pre-conditions

- Phase 8 (e2e) completed

## Process Overview

```
Step 9:  Merge worktree → main workspace
Step 10: Post-merge code review (Round 1)
Step 11: Post-merge E2E (Round 1)
Step 12: Round 2 code review
Step 13: Round 2 E2E (final confirmation)
```

## Step-by-Step Instructions

### Step 0: Load Learning Context

Read `state/learnings.md` from the dev-flow skill directory. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 9: Merge

#### 9.1 Invoke finishing-a-development-branch Skill

**调用上游 skill** 执行合并：

```
Skill("finishing-a-development-branch")，附加以下约束：
1. 选择"本地合并"选项
2. 合并前先确认 merge base
3. 合并冲突时暂停等待手动解决
```

#### 9.2 Compile Verify

```bash
# Kill old Java process first (CLAUDE.md mandatory)
tasklist //FI "IMAGENAME eq java.exe" && taskkill //F //PID <pid>

mvn clean install -DskipTests
```

#### 9.3 List Changed Files

Present merged changes to user for confirmation.

### Step 10: Post-Merge Code Review (Round 1)

**调用 Phase 07 的 review 流程**（4 专家并行 review 合并后代码）：

```
dispatch 4 expert agents:
- Agent(mes-architect) + prompts/review-architect.md
- Agent(mes-backend) + prompts/review-backend.md
- Agent(mes-frontend) + prompts/review-frontend.md
- Agent(mes-database) + prompts/review-database.md

Git diff: {merge_base}...HEAD
Context: merged code in main workspace
```

Fix Critical/Important issues. Record in flow-state.

### Step 11: Post-Merge E2E (Round 1)

**调用 e2e-test skill** 重新执行全量测试：

```
Skill("e2e-test")，附加以下约束：
1. 在主工作区执行
2. 使用同一份测试文档和测试数据
3. 全量执行（P0 + P1 + P2）
```

Record results. If P0 fails → diagnose → fix → go back to Step 10.

### Step 12: Round 2 Code Review

**调用 requesting-code-review skill**，只 review Round 1 修复的代码：

```
dispatch relevant experts (only those whose areas had changes)
Git diff: fixes only
```

Fix remaining issues. Recompile.

### Step 13: Round 2 E2E (Final Confirmation)

**调用 e2e-test skill** 最终全量复跑：

```
Skill("e2e-test")
全量执行
```

**Requirement**: All P0 and P1 must pass.

If fails → diagnose → fix → go back to Step 12 (max 2 additional loops).

### Step 14: Update Flow State

- Phase 9 status: `completed`
- Record all review rounds and E2E results
- Record final verdict

### Step 15: Prompt User

```
合并验证完成，建议下一步: /dev-flow:commit
```

### Step 16: Capture Learning

Record to flow-state's learning section:
- Merge conflict patterns
- Regressions found in post-merge E2E
- Review issues specific to merged code
- Round-to-round improvement patterns

Format: `| {date} | {category} | {issue} | {round} | {prevention} |`

## Error Handling Flow

```
Merge conflict → pause for manual resolution
Review finds Critical → fix → go back to Step 10
E2E failure → diagnose fix → go back to Step 11
Round 2 still has failures → escalate to user
```

## Gate Conditions

- Merge completed without unresolved conflicts
- Compilation passes in main workspace
- Round 1 review: all Critical/Important resolved
- Round 1 E2E: all P0 pass
- Round 2 review: no new Critical/Important
- Round 2 E2E: all P0 and P1 pass
