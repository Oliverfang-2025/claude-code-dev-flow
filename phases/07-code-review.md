# Phase 07 — Code Review

> Trigger: `/dev-flow:code-review` (manual) or automatic after implementation completes.

## Objective

Expert panel review of implemented code. Dispatch specialist agents to review the git diff, aggregate findings, and auto-fix or escalate.

## Upstream Dependency

- **requesting-code-review** skill — 提供 code review 发起方法论
- 更新策略：运行时调用，上游更新自动生效，无需同步

## Pre-conditions

- Phase 6 (implement) completed — code changes exist in worktree
- Design document available for reference

## Trigger Modes

| Trigger | Scope | Experts |
|---------|-------|---------|
| Auto (after implement) | `code` | backend, frontend, database |
| Manual `--scope=design` | `design` | architect, database |
| Manual `--scope=full` | `full` | all 4 experts |
| Manual without `--scope` | `full` | all 4 experts |

## Step-by-Step Instructions

### Step 0: Load Learning Context

Read `state/learnings.md` from the dev-flow skill directory. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 1: Get Git Diff

```bash
git log --oneline -20  # identify base SHA
git diff {base_sha}...HEAD
```

### Step 2: Load Review Templates

Read review context templates from `prompts/`:
- `prompts/review-architect.md`
- `prompts/review-backend.md`
- `prompts/review-frontend.md`
- `prompts/review-database.md`

### Step 3: Invoke requesting-code-review Skill + Parallel Expert Agents

**调用上游 skill 框架**，结合 dev-flow 的并行专家调度：

```
Skill("requesting-code-review")，附加以下约束：
1. 根据 scope 确定参与专家
2. 并行 dispatch 多个 Agent（每个专家一个）
3. 每个 Agent 接收：
   - 对应的 review context template
   - 设计文档路径
   - git diff 范围
4. 产出格式: Critical / Important / Minor 分级
```

**并行 dispatch 参考**：

```
Agent(mes-architect, prompt=review-architect context + design doc + git diff)
Agent(mes-backend, prompt=review-backend context + design doc + git diff)
Agent(mes-frontend, prompt=review-frontend context + design doc + git diff)
Agent(mes-database, prompt=review-database context + design doc + git diff)
```

### Step 4: Aggregate Results

Combine all expert reports by severity: Critical / Important / Minor

### Step 5: Handle Results — Auto-Fix Loop

| Severity | Action |
|----------|--------|
| Critical | Auto-fix → recompile → re-dispatch (max 3 rounds) |
| Important | Auto-fix → mark for re-review |
| Minor | Record, don't block |

**Critical escalation** (after 3 rounds): Present to user, wait for decision.

### Step 6: Write Results to Flow-State

Record: scope, experts, rounds, issues found/resolved, final verdict.

### Step 7: Update Flow State

- Phase 7 status: `completed`

### Step 8: Prompt User

```
代码评审完成，建议下一步: /dev-flow:e2e
```

### Step 9: Capture Learning

Record to flow-state's learning section:
- Review issues by category (Critical/Important/Minor counts per expert)
- Auto-fix success/failure rate
- Issues that required multiple fix rounds
- False positives from reviewers

Format: `| {date} | {category} | {issue} | {count} | {prevention} |`

## Gate Conditions

- All Critical issues resolved
- All Important issues resolved or deferred
- Code compiles cleanly after fixes
