# Phase 02 — Design Review

> Trigger: `/dev-flow:review` or automatic after design phase.

## Required Reading

执行本 phase 前必须先 Read 项目级真源（避免内嵌弱版规则）：

1. `{{config.project_rules.review_strategy}}` — 4 视角并行审查 + Critical/Important/Minor/**Praise** 4 档严重等级 + 最多 3 轮修复循环；如未配置则 Read `{skill_base}/references/governance/review-strategy.md`
2. `{{config.project_rules.anti_hallucination}}` — 评审时核对引用清单是否真实；如未配置则 Read `{skill_base}/references/governance/design-plan-anti-hallucination.md`

> **缺失处理**：rule 未配置且 `.claude/rules/` 文件不存在时，WARN 并降级 Read `{skill_base}/references/governance/{同名}.md` fallback（不静默跳过）。详见 `phases/_common.md §required-reading`。

## Objective

Expert panel review of the design document. Dispatch 4 specialist views in parallel (powered by `js-cim-verifier`), aggregate findings, and either auto-fix or escalate.

## Pre-conditions

- Flow-state file exists and Phase 1 (design) is `completed`
- Design document exists at the path recorded in flow-state

## Step-by-Step Instructions

### Step 0: Load Learning Context

Read `.dev-flow/learnings.md` from the project root. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 1: Load Context

1. Read the flow-state file — confirm Phase 1 status is `completed`
2. Extract the design-doc path from flow-state
3. Read the design document
4. Read `prompts/review-architect.md`, `prompts/review-backend.md`, `prompts/review-frontend.md`, `prompts/review-database.md` as context templates for each expert

### Step 2: Parallel Dispatch Expert Agents

Launch 4 expert agents simultaneously:

| View          | Agent + Prompt                                       | Review Focus                                         |
|---------------|------------------------------------------------------|------------------------------------------------------|
| Architecture  | `Agent(general-purpose, prompt=review-architect.md)` | Cross-module consistency, flow completeness, API design, scalability |
| Backend       | `Agent(general-purpose, prompt=review-backend.md)`   | Domain model, service layer, MyBatis patterns, error handling |
| Frontend      | `Agent(general-purpose, prompt=review-frontend.md)`  | Component structure, API integration, permission directives, UX |
| Database      | `Agent(general-purpose, prompt=review-database.md)`  | Table design, indexing, data integrity, migration safety |

Each expert receives:
- Their review context template (from `prompts/review-{role}.md`)
- The full design document content
- Instructions to output findings in a structured format:

```
## {Expert} Review Findings

### Critical
- [C1] {finding} — {location} — {recommendation}

### Important
- [I1] {finding} — {location} — {recommendation}

### Minor
- [M1] {finding} — {location} — {recommendation}
```

### Step 3: Aggregate Results

Combine all 4 expert reports, grouping by severity:

**Critical** — Issues that would cause system failure, data corruption, or security breach.
**Important** — Issues that would cause incorrect behavior or poor maintainability.
**Minor** — Style, naming, or minor optimization suggestions.

### Step 4: Write Review Results to Flow-State

Append to the flow-state file:

```
### Phase 2: Review

#### Review #1 — {timestamp}

**Experts dispatched**: architect, backend, frontend, database

**Critical Issues**: {count}
{list if any}

**Important Issues**: {count}
{list if any}

**Minor Issues**: {count}
{list if any}

**Verdict**: {passed | auto-fixing | blocked}
```

### Step 5: Handle Results

Decision logic:

| Condition                          | Action                                                                 |
|------------------------------------|------------------------------------------------------------------------|
| No Critical AND No Important       | Mark review as **passed**. Proceed to Step 6.                         |
| Has Important, No Critical         | **Auto-fix**: apply fixes to design doc, re-dispatch affected experts only (max 3 rounds). |
| Has Critical                       | **Block**: list all Critical issues, pause for user decision.          |

**Auto-fix loop** (max 3 rounds):
1. Apply recommended fixes to the design document
2. Re-dispatch only the experts who reported Important issues
3. If new Critical issues appear → escalate to user
4. If only Minor remain → mark passed
5. Record each round in flow-state as Review #2, Review #3, etc.

**Critical escalation**:
- Present all Critical issues to user with full context
- Ask: "设计评审发现 {N} 个严重问题，请决定处理方式：1) 修改设计 2) 调整需求 3) 跳过（不推荐）"（向用户提问：Claude Code: AskUserQuestion；其他: 直接输出问题等待回复）
- Wait for user response before proceeding

### Step 6: Update Flow State

- Phase 2 status: `completed`
- Record final review verdict and any applied fixes

### Step 7: Prompt User

```
设计评审通过，建议下一步: /dev-flow:test-doc
```

### Step 8: Capture Learning

Record to flow-state's learning section:
- Most common review issues by category
- Issues that required multiple fix rounds
- Expert disagreements (experts gave conflicting advice)
- Review gaps (issues found later that review missed)

Format: `| {date} | {category} | {issue} | {rounds} | {prevention} |`

## Gate Conditions

- All Critical issues resolved (none remaining)
- All Important issues either fixed or explicitly deferred by user
- Design document updated with all fixes applied
- All 4 experts have submitted their review (no missing reports)


