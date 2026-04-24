# Phase 09 — Merge & Verify

> Trigger: `/dev-flow:merge-verify` or automatic after E2E testing completes.

## Objective

Merge the worktree branch back to the main workspace and perform 2 rounds of code review + E2E testing to ensure integration quality.

## Pre-conditions

- Phase 5 (worktree) completed — worktree exists with feature branch
- Phase 6 (implement) completed — all code changes made
- Phase 7 (code-review) completed — code approved in worktree
- Phase 8 (e2e) completed — E2E tests pass in worktree

## Process Overview

```
Step 9:  Merge worktree → main workspace
Step 10: Post-merge code review (Round 1)
Step 11: Post-merge E2E (Round 1)
Step 12: Round 2 code review
Step 13: Round 2 E2E (final confirmation)
```

## Step-by-Step Instructions

### Step 9: Merge

#### 9.1 Exit Worktree

Use the `ExitWorktree` tool to switch back to the main workspace.

- Verify current working directory is back to the main project root
- Verify git branch is the target merge branch (e.g., `dev01`)

#### 9.2 Merge Branch Code

```bash
# Ensure main workspace is up to date
git pull origin dev01

# Merge feature branch
git merge feature/{YYYYMMDD}-{short-description}
```

#### 9.3 Handle Merge Conflicts

If merge conflicts occur:
1. List all conflicted files: `git diff --name-only --diff-filter=U`
2. Present conflict list to user
3. **Pause for manual resolution** — do NOT auto-resolve conflicts
4. After user resolves: `git add . && git commit`

#### 9.4 Compile Verify

```bash
# Kill old Java process first (CLAUDE.md mandatory)
tasklist //FI "IMAGENAME eq java.exe" && taskkill //F //PID <pid>

mvn clean install -DskipTests
```

If compilation fails after merge:
- Diagnose: likely integration issue with code that changed in main workspace
- Fix the conflict or adjust code
- Recompile
- Do NOT proceed until compilation succeeds

#### 9.5 List Changed Files for User Confirmation

```bash
# List all files changed in the merge
git diff HEAD~1 --name-status
```

Present to user for confirmation before proceeding to review rounds.

### Step 10: Post-Merge Code Review (Round 1)

#### 10.1 Get Full Merged Diff

```bash
git diff {base_branch}...HEAD
```

#### 10.2 Parallel 4-Expert Review

Dispatch all 4 experts simultaneously:
- `mes-architect` — cross-module impact, integration issues
- `mes-backend` — merged code correctness, new conflicts
- `mes-frontend` — merged UI consistency, route conflicts
- `mes-database` — DDL conflicts, data integrity

Each expert reviews the full merged diff against the design doc.

#### 10.3 Fix Issues

- Critical → fix immediately, recompile
- Important → fix immediately
- Minor → record only

#### 10.4 Record in Flow-State

```
### Phase 9: Merge & Verify

#### Step 9: Merge
- merged from: feature/{branch-name}
- conflicts: {none | list of files}
- compile: {success|failed}

#### Step 10: Code Review Round 1
- experts: architect, backend, frontend, database
- Critical: {count} → {resolved}
- Important: {count} → {resolved}
- Minor: {count}
```

### Step 11: Post-Merge E2E (Round 1)

#### 11.1 Environment Check

Verify services are running in the main workspace:
- Backend on 8900
- Frontend on 3400
- Database on 5432

#### 11.2 Re-Run Full E2E

Execute all test cases from the test document:

```bash
cd ktg-mes-ui && npx playwright test --reporter=list
```

#### 11.3 Record Results

- Log all results to flow-state
- Identify any regressions (tests that passed in worktree but fail now)

#### 11.4 Handle Failures

If any P0 test fails:
- Diagnose root cause (merge issue vs environment vs new bug)
- Fix and recompile
- Go back to Step 10 (re-review after fix)

### Step 12: Round 2 Code Review

#### 12.1 Review Fixes from Round 1

- Only review the diff of fixes applied in Step 10.3 and Step 11.4
- Dispatch relevant experts (only those whose areas had changes)

#### 12.2 Fix Remaining Issues

- Fix any issues found in the review
- Recompile

### Step 13: Round 2 E2E (Final Confirmation)

#### 13.1 Full E2E Re-Run

Execute the complete test suite one final time:

```bash
cd ktg-mes-ui && npx playwright test --reporter=list
```

#### 13.2 All Must Pass

**Requirement**: All P0 and P1 test cases must pass. P2 failures are acceptable but must be documented.

If any P0/P1 test fails:
- Diagnose → fix → go back to Step 12
- Max 2 additional loops before escalating to user

#### 13.3 Record Final Results

```
#### Step 13: E2E Round 2 (Final)
- Total: {N}, Passed: {N}, Failed: {N}
- P0: {N}/{N} passed
- P1: {N}/{N} passed
- Verdict: {passed|failed}
```

### Step 14: Update Flow State

- Phase 9 status: `completed`
- Record all review rounds and E2E results
- Record final verdict

### Step 15: Prompt User

```
合并验证完成，建议下一步: /dev-flow:commit
```

## Error Handling Flow

```
Merge conflict → pause for manual resolution → resume at 9.3
Review finds Critical → fix → go back to Step 10
E2E failure → diagnose fix → go back to Step 11
Round 2 still has failures → escalate to user (max loops reached)
```

## Gate Conditions

- Merge completed without unresolved conflicts
- Compilation passes cleanly in main workspace
- Round 1 code review: all Critical/Important resolved
- Round 1 E2E: all P0 tests pass
- Round 2 code review: no new Critical/Important issues
- Round 2 E2E: all P0 and P1 tests pass
- No regressions compared to worktree E2E results
