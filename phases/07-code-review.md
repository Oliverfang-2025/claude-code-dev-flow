# Phase 07 — Code Review

> Trigger: `/dev-flow:code-review` (manual) or automatic after implementation completes.
> Also available as: `/dev-flow:review-code`

## Objective

Expert panel review of implemented code. Dispatch specialist agents to review the git diff, aggregate findings, and auto-fix or escalate.

## Pre-conditions

- Phase 6 (implement) completed — code changes exist in worktree
- Working in a git worktree with commits or uncommitted changes
- Design document available for reference

## Trigger Modes

| Trigger                         | Scope           | Experts Dispatched           |
|---------------------------------|-----------------|------------------------------|
| Auto (after implement)          | `code`          | backend, frontend, database  |
| Manual with `--scope=design`    | `design`        | architect, database          |
| Manual with `--scope=full`      | `full`          | all 4 experts                |
| Manual without `--scope`        | `full`          | all 4 experts                |

## Step-by-Step Instructions

### Step 1: Get Git Diff

Determine the diff range:

```bash
# Find the base SHA (before implementation started)
git log --oneline -20  # identify first commit of this feature

# Get full diff
git diff {base_sha}...HEAD
```

If there are uncommitted changes:
```bash
git diff  # unstaged
git diff --cached  # staged
```

### Step 2: Determine Review Scope

Based on trigger mode (see table above), select which experts to dispatch.

### Step 3: Load Review Templates

Read the review context templates for each dispatched expert:
- `prompts/review-architect.md`
- `prompts/review-backend.md`
- `prompts/review-frontend.md`
- `prompts/review-database.md`

### Step 4: Parallel Dispatch Expert Agents

Launch selected expert agents simultaneously. Each expert receives:
- Their review context template
- The design document path
- The git diff content
- Instructions to output findings in structured format:

```
## {Expert} Code Review Findings

### Critical
- [C1] {file}:{line} — {issue description}
  - Current code: `{code_snippet}`
  - Recommended fix: `{fix_description}`

### Important
- [I1] {file}:{line} — {issue description}
  - Recommendation: {fix}

### Minor
- [M1] {file}:{line} — {style/naming suggestion}
```

**Review focus per expert**:

| Expert         | Review Focus                                                              |
|----------------|---------------------------------------------------------------------------|
| mes-architect  | Cross-module coupling, API contract consistency, scalability concerns     |
| mes-backend    | Service logic correctness, MyBatis SQL injection, error handling, N+1 queries |
| mes-frontend   | Component lifecycle, API error handling, permission enforcement, XSS     |
| mes-database   | DDL correctness, index usage, transaction safety, migration idempotency  |

### Step 5: Aggregate Results

Combine all expert reports by severity:

```markdown
## Code Review Summary

### Critical ({count})
{consolidated list}

### Important ({count})
{consolidated list}

### Minor ({count})
{consolidated list — recorded but not blocking}
```

### Step 6: Handle Results — Auto-Fix Loop

Decision logic:

| Severity   | Action                                                                          |
|------------|---------------------------------------------------------------------------------|
| Critical   | **Auto-fix** → recompile → re-dispatch expert review (max 3 rounds)             |
| Important  | **Auto-fix** → mark for re-review                                               |
| Minor      | Record only, do not block                                                       |

**Auto-fix loop** (max 3 rounds):
1. Apply recommended fixes to the code
2. Run compile check: `mvn clean install -DskipTests`
3. If compile fails → fix compile error first, then re-dispatch
4. Re-dispatch the experts who reported the issues
5. If new Critical issues in round 2 or 3 → escalate to user
6. If only Minor remain → mark review passed

**Critical escalation** (after 3 rounds of unsuccessful auto-fix):
- Present all unresolved Critical issues to user
- Ask: "代码评审发现 {N} 个严重问题无法自动修复，请决定：1) 手动修改 2) 调整设计 3) 接受风险（不推荐）"
- Wait for user response

### Step 7: Write Review Results to Flow-State

Append to the flow-state file:

```
### Phase 7: Code Review

#### Review Round 1 — {timestamp}
**Scope**: {code|design|full}
**Experts**: {list}
**Critical**: {count} → {resolved count}
**Important**: {count} → {resolved count}
**Minor**: {count}

{Repeat for Round 2, 3 if applicable}

**Final Verdict**: {passed|escalated}
```

### Step 8: Update Flow State

- Phase 7 status: `completed`
- Record: review rounds, issues found/resolved, final verdict

### Step 9: Prompt User

```
代码评审完成，建议下一步: /dev-flow:e2e
```

## Gate Conditions

- All Critical issues resolved (auto-fixed or user-acknowledged)
- All Important issues resolved or explicitly deferred
- Code compiles cleanly after all fixes applied
- At least 1 round of expert review completed (more if issues were found)
- No auto-fix loop exceeded 3 rounds (escalated to user if so)
