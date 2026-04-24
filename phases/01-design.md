# Phase 01 — Design

> Trigger: `/dev-flow:design` or automatic first phase of dev-flow.

## Objective

Gather requirements interactively and produce a comprehensive design document following the 8-point structure with 13 chapters.

## Step-by-Step Instructions

### Step 1: Initialize Flow State

Create a flow-state tracking file:

- **Path**: `PLAN/YYYYMMDD_NN_xxx-flow-state.md`
- **Content**: Track all 10 phases with status (`pending` / `in_progress` / `completed`):

```
# Flow State — {feature-name}

- flow-id: YYYYMMDD_NN_xxx
- created: {timestamp}
- branch: (pending worktree creation)

## Phase Status

| # | Phase         | Status    | Started | Completed |
|---|---------------|-----------|---------|-----------|
| 1 | design        | in_progress | ...   |           |
| 2 | review        | pending   |         |           |
| 3 | test-doc      | pending   |         |           |
| 4 | plan          | pending   |         |           |
| 5 | worktree      | pending   |         |           |
| 6 | implement     | pending   |         |           |
| 7 | code-review   | pending   |         |           |
| 8 | e2e           | pending   |         |           |
| 9 | merge-verify  | pending   |         |           |
|10 | commit        | pending   |         |           |

## Phase Details

### Phase 1: Design
- design-doc: PLAN/YYYYMMDD_NN_xxx-design.md
- status: in_progress
```

### Step 2: Load Design Template

Read `prompts/design-template.md` to get the output skeleton structure. Use it as the mandatory document outline.

### Step 3: Interactive Requirement Gathering

Conduct a brainstorming-style interview, **one question at a time**:

1. **Background** — What problem are we solving? What is the current pain point?
2. **Success Criteria** — How do we know this is done? (quantified: response time, throughput, error rate)
3. **Roles** — Who uses this? (operator, admin, auditor, system)
4. **Scope** — Which modules are involved? (wm, pro, qc, om, dv, sys, wf)

**Anti-Hallucination Protocol (mandatory for each module mentioned):**

- **Backend**: `Read` actual Java files to confirm class signatures, import paths, package structure
- **Database**: Query actual DB schema for field names, constraints, enums, existing data
- **Frontend**: Read actual Vue files to confirm component names, API calls, permission directives (`v-hasPermi`)
- **Never assume** field names, table structures, or API signatures — always verify against real code/data

### Step 4: Produce Design Document

Write the design document to `PLAN/YYYYMMDD_NN_xxx-design.md` with these 13 chapters:

**Point 1: Background & Goals**
- Problem statement with current-state metrics
- Quantified success criteria (e.g., "reduce processing time from 5min to 30s")
- Stakeholder roles and responsibilities

**Point 2: Business Flows**
- Scenario overview table
- Per scenario:
  - Main flow (happy path) with ASCII sequence chart
  - At least 2 exception branches (e.g., validation failure, permission denied, concurrent conflict)
  - At least 2 boundary cases (e.g., empty result, max capacity, data type edge)

**Point 3: Feature Description**
- Per feature: purpose, trigger, actor
- JSON input sample and JSON output sample for every feature
- State transitions if applicable

**Point 4: Data Definition**
- Per table: field name, type, constraint, data source, data destination, example value
- Data flow closure verification: SQL queries proving data can be traced from input to output
- ER diagram (ASCII or mermaid)

**Point 5: Rules & Constraints**
- Business rules (validation, calculation, state machine)
- Permission requirements (mapped to `sys_menu`)
- Rate limits and concurrency controls
- System constraints (file size, batch limits)

**Point 6: Boundary & Scope**
- IN SCOPE with P0/P1/P2 priority
- OUT OF SCOPE explicitly listed
- Future plans / Phase 2 items

**Point 7: Acceptance Criteria**
- Functional criteria (per feature, quantified)
- Performance criteria (response time, concurrent users)
- Security criteria (permission enforcement, data isolation)

**Point 8: Priority & Version**
- Development sequencing (which features first)
- Team assignment (if multi-person)
- Version plan (v1.0 scope vs v1.1 scope)

**Chapter 9: API Design**
- Endpoint path, method, request/response schema
- Error codes and messages
- Pagination / sorting rules

**Chapter 10: Backend Layers**
- Domain entity fields
- Mapper XML queries
- Service interface methods
- Controller endpoints
- Follow project conventions: package paths, naming patterns

**Chapter 11: Frontend Pages**
- ASCII wireframes for each page
- Field interaction rules (visible/enabled/required conditions)
- Button state rules (when enabled/disabled)
- Route config and menu registration

**Chapter 12: Change Impact Analysis**
- Affected existing files (list with paths)
- Rollback plan
- Deployment checklist (DDL order, config changes, cache clear)

**Chapter 13: DB Scripts**
- CREATE TABLE IF NOT EXISTS (idempotent)
- ALTER TABLE (safe, column additions only)
- Seed data INSERT (sys_menu, sys_dict_type, sys_dict_data)
- Index creation
- Script path: `ktg-mes/sql/upgrade/YYYYMMDD/`

### Step 5: Update Flow State

Update the flow-state file:
- Phase 1 status: `completed`
- Record design-doc path

### Step 6: Prompt User

```
设计文档已完成，建议下一步: /dev-flow:review
```

## Gate Conditions

The design phase is NOT complete until ALL of the following are satisfied:

1. **All 13 chapters filled** — no blank placeholders, no "TBD" sections
2. **Each scenario has**:
   - Main flow + at least 2 exception branches + at least 2 boundary cases
3. **Each feature has**:
   - JSON input sample
   - JSON output sample
4. **Data closure verification**:
   - SQL included that traces data from input through processing to output
5. **Anti-hallucination verified**:
   - Every referenced file path confirmed to exist (via Glob/Read)
   - Every referenced class/method confirmed via Read
   - Every referenced DB field confirmed via query

If any gate condition fails, loop back and complete the missing section before declaring Phase 1 done.
