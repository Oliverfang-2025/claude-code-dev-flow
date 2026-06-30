# Phase 09 — Merge & Verify

> Trigger: `/dev-flow:merge-verify` or automatic after business closure verification completes.

## Objective

Merge the worktree branch back to the main workspace. Code review and E2E testing rounds are **preset-aware**: standard = 1 round each; full = 2 rounds each (1st round + Critical fix + 2nd round cross-verification).

> 与 Phase 07 (WT 内 review) + Phase 08 (WT 内 E2E) 形成总 3 轮上限（review-strategy.md §自动修复循环规则）。Phase 09 不再做第二轮 review/E2E，避免冗余；如有 Critical 残留按 review-strategy 在本阶段内最多再修复 3 次。

## Required Reading

执行本 phase 前必须先 Read 项目级真源：

1. `.claude/rules/review-strategy.md` — 自动修复循环规则（最多 3 轮）；严重等级（Critical/Important/Minor/Praise）
2. `.claude/rules/e2e-real-data-validation.md` — 主工作区跑 E2E 时仍需角色矩阵 + JAR 时间戳核对

## Upstream Dependencies（自包含，v2.0）

分支合并方法论、code review 发起方法论、E2E 测试执行方法论均已内嵌于子 skill：
- `dev-flow:merge-verify` — 包含合并方法论
- `dev-flow:code-review` — 包含审查方法论
- `dev-flow:e2e` — 包含 E2E 测试全流程

## Pre-conditions

- Phase 8 (e2e) completed
- Phase 8b (verify) completed
- Worktree code review (Phase 07) passed
- Worktree E2E (Phase 08) passed

## Process Overview

```
Step 1: Merge worktree → main workspace
Step 2: Compile verify in main workspace
Step 3: List changed files
Step 4: Post-merge code review (1 round, max 3 fix iterations per review-strategy)
Step 5: Post-merge E2E (1 round, P0+P1 must pass)
Step 6: Update flow state
Step 7: Cleanup worktree flow link
Step 8: Prompt user
Step 9: Capture learning
```

## Step-by-Step Instructions

### Step 0: Load Learning Context

Read `.dev-flow/learnings.md` from the project root. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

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

### Step 2: List Changed Files

Present merged changes to user for confirmation.

### Step 3: Post-Merge Code Review

**5 专家并行 review 合并后代码（含质量审计）**：

```
dispatch 5 expert agents:
- Agent(subagent_type="general-purpose", prompt from prompts/review-architect.md)
- Agent(subagent_type="general-purpose", prompt from prompts/review-backend.md)
- Agent(subagent_type="general-purpose", prompt from prompts/review-frontend.md)
- Agent(subagent_type="general-purpose", prompt from prompts/review-database.md)
- Agent(subagent_type="general-purpose", prompt from prompts/review-audit.md)

Git diff: {merge_base}...HEAD
Context: merged code in main workspace
```

按 `.claude/rules/review-strategy.md` 自动修复循环：
- Critical → 自动修复 → 重审（**最多 3 轮**）
- Important → 修复或用户确认跳过
- Minor → 记录不阻塞
- Praise → 记录到 learnings

3 轮后仍有 Critical → 暂停，向用户提问（按平台：Claude Code: AskUserQuestion；其他: 直接输出等待回复）。

### Step 4: Post-Merge E2E

**调用 E2E 测试能力**重新执行全量测试（自包含，v2.0）：
- Claude Code: `Skill("dev-flow:e2e")` 或 Read `skills/dev-flow-e2e/SKILL.md`
- 其他平台: Read `skills/dev-flow-e2e/SKILL.md` 并按其 5 阶段执行

附加以下约束：
1. 在主工作区执行
2. 使用同一份测试文档和测试数据
3. 全量执行（P0 + P1）
```

**Requirement**: All P0 and P1 must pass.

If P0 fails → diagnose → fix → 回到 Step 3 重审修复部分（计入 3 轮上限）。

### Step 5: Update Flow State

- Phase 9 status: `completed`
- Record review round result + E2E result
- Record final verdict

### Step 6: Cleanup Worktree Flow Link

清理主仓库中的 worktree flow-state 指针，避免后续同名分支误写旧状态：

```bash
python scripts/dev_flow_state.py cleanup-worktree-link \
  --primary-repo-root {primary_repo_root} \
  --branch {branch_name}
```

### Step 7: Prompt User

```
合并验证完成，建议下一步: /dev-flow:commit
```

### Step 8: Capture Learning

Record to flow-state's learning section:
- Merge conflict patterns
- Regressions found in post-merge E2E
- Review issues specific to merged code

Format: `| {date} | {category} | {issue} | {round} | {prevention} |`

## Error Handling Flow

```
Merge conflict → pause for manual resolution
Review finds Critical → fix → go back to Step 3 (max 3 rounds)
E2E failure → diagnose fix → go back to Step 3 then re-run Step 4
3 轮后仍 Critical → escalate to user（Claude Code: AskUserQuestion；Codex: 直接提问）
stale in_progress → generate RESUME.md, rerun merge/compile/review/E2E evidence for the current Phase, then continue unverified checkpoint tasks
```

## Gate Conditions

- Merge completed without unresolved conflicts
- Compilation passes in main workspace
- Code review: all Critical resolved within 3 rounds; Important resolved or user-confirmed skipped
- Post-merge E2E: all P0 and P1 pass


