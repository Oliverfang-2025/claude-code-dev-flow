# Phase 03 — Test Document Generation

> Trigger: `/dev-flow:test-doc` or automatic after design review passes.

## Objective

Generate a comprehensive test document with idempotent test data SQL and per-scenario test cases covering normal, exception, boundary, and chain flows.

## Pre-conditions

- Phase 1 (design) completed
- Phase 2 (review) completed — design document approved
- Design document available at path recorded in flow-state

## Required Reading

执行本 phase 前必须先 Read 项目级真源：

1. `{{config.project_rules.e2e_validation}}` — 真实角色矩阵（禁 admin 兼任）+ 探测优先 + No-bypass；测试用例必须按角色组织；如未配置则 Read `{skill_base}/references/governance/e2e-real-data-validation.md`

> **缺失处理**：rule 未配置且 `.claude/rules/` 文件不存在时，WARN 并降级 Read `{skill_base}/references/governance/e2e-real-data-validation.md` fallback（不静默跳过）。详见 `phases/_common.md §required-reading`。

## Step-by-Step Instructions

### Step 0: Load Learning Context

Read `.dev-flow/learnings.md` from the project root. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 1: Extract Design Content

Read the design document and extract:

- All scenarios (Chapter 2: Business Flows) — main flows, exception branches, boundary conditions
- All features with input/output JSON samples (Chapter 3)
- Data model and table definitions (Chapter 4)
- Rules and constraints (Chapter 5)
- Acceptance criteria (Chapter 7)
- API endpoints (Chapter 9)
- Frontend page wireframes (Chapter 11)

### Step 2: Generate Test Base Data SQL

Create idempotent INSERT statements from the data model:

```sql
-- Test base data — auto-generated, idempotent
-- Table: {table_name}

-- Clear existing test data (by test marker or specific IDs)
DELETE FROM {table_name} WHERE {id_column} IN ({test_ids});

-- Insert test data
INSERT INTO {table_name} ({columns}) VALUES ({values})
ON CONFLICT ({conflict_columns}) DO UPDATE SET
  {column} = EXCLUDED.{column}, ...;
```

Requirements:
- Every foreign key resolved — referenced data must exist
- Use deterministic IDs for reproducibility
- Include enough variety for boundary testing (empty strings, max length, special characters, unicode)
- All test data marked or identifiable as test data (for cleanup)

### Step 3: Generate Per-Scenario Test Cases

For each scenario from Chapter 2, generate test cases:

**Normal (N)** — Happy path:
- At least 1 full flow execution per scenario
- At least 1 data variant (different input values) per scenario

**Exception (E)** — Error paths:
- Cover every exception branch defined in the design doc
- Each exception gets its own test case

**Boundary (B)** — Edge cases:
- Cover every boundary condition defined in the design doc
- Each boundary condition gets its own test case

**Chain (CHAIN)** — End-to-end:
- At least 1 full chain covering all P0 scenarios in sequence
- Data flows from one scenario output to the next scenario input
- **封测启用时（`config.patterns_enabled` 含 `semicon/*`）CHAIN 升级**：除顺序跑 P0 场景外，必须额外含：
  - **反向追溯链**：给一个 die/Lot → 反查全部生产履历（见 `patterns/semicon/traceability-model.md` 向上追溯 SQL）
  - **Split/Merge 数量守恒链**：Split → 子 Lot 加工 → Merge，全程数量守恒校验（见 `patterns/semicon/lot-state-machine.md`）
  - **审计动线链**：一次状态变更 → 审计日志写入 → 链式哈希完整（见 `patterns/semicon/data-integrity.md`）

### 用例分级（封测启用时增 P0-业务红线）

> 封测/强领域项目启用时，在 P0 之上新增 `P0-业务红线` 标记；通用项目保持 P0/P1/P2 不变。

| 级别 | 定义 | 失败影响 |
|------|------|---------|
| `P0` | 主链路阻断用例 | 任一失败则全流程 FAIL |
| `P0-业务红线`（封测启用时） | 追溯完整/状态机零非法转移/审计可演示/数量守恒 | **任一失败即全流程 FAIL，不受 P0 通过率稀释** |
| `P1` | 重要支撑能力 | 允许失败但需记录风险，不得破坏数据链 |
| `P2` | 可用性回归 | 可记 warning，不阻断主链 |

> P0-业务红线是 P0 的子集但优先级最高：即使其他 P0 全过，只要任一红线用例 FAIL，整个 E2E Gate 阻断（不降级为 warning）。

### Step 4: Write Each Test Case

Each test case must include:

```markdown
### TC-S{scenario_nn}-{type}-{nnn}: {title}

**Type**: {N|E|B|CHAIN}
**Priority**: {P0|P1|P2}
**Preconditions**:
- {precondition 1}
- {precondition 2}

**Test Data**:
| Field | Value |
|-------|-------|
| field1 | value1 |
| field2 | value2 |

**Operation Steps**:
| Step | Page | Action | Input | Expected Response |
|------|------|--------|-------|-------------------|
| 1 | {page} | {click/input/select} | {value} | {expected behavior} |
| 2 | {page} | {action} | {value} | {expected behavior} |

**DB Verification SQL**:
```sql
SELECT ... FROM ... WHERE ...;
-- Expected: {row count / field value}
```
```

**TC Numbering Convention**:
- Format: `TC-S{NN}-{TYPE}-{NNN}`
- `NN`: scenario number (01-99)
- `TYPE`: N (normal), E (exception), B (boundary)
- `NNN`: sequential number within scenario and type
- Chain tests: `TC-CHAIN-{NNN}`

Examples: `TC-S01-N-001`, `TC-S01-E-001`, `TC-S02-B-001`, `TC-CHAIN-001`

### Step 5: Generate Summary Table

Create a summary table of all test cases:

```markdown
## Test Case Summary

| TC-ID | Scenario | Type | Description | Priority | Status |
|-------|----------|------|-------------|----------|--------|
| TC-S01-N-001 | Scenario 1 | N | Full happy flow | P0 | pending |
| TC-S01-E-001 | Scenario 1 | E | Validation failure | P0 | pending |
| TC-S02-B-001 | Scenario 2 | B | Max capacity | P1 | pending |
| TC-CHAIN-001 | All P0 | CHAIN | End-to-end chain | P0 | pending |

**Totals**: {N} Normal, {N} Exception, {N} Boundary, {N} Chain = {Total} test cases
```

### Step 6: Save Test Document

Save to: `PLAN/YYYYMMDD_NN_xxx-test-plan.md`

Document structure:
1. Overview (referenced design doc, test scope)
2. Test Base Data SQL
3. Test Cases (grouped by scenario)
4. Test Case Summary Table
5. Test Execution Notes (environment requirements, prerequisites)

### Step 7: Update Flow State

Update the flow-state file:
- Phase 3 status: `completed`
- Record test-doc path
- Record total test case count

### Step 8: Prompt User

```
测试文档已完成，建议下一步: /dev-flow:plan
```

### Step 9: Capture Learning

Record to flow-state's learning section:
- Scenarios that were hard to generate test cases for
- Test data preparation issues
- Coverage gaps discovered
- New boundary cases found during generation

Format: `| {date} | {learning} | {trigger} | {prevention} |`

## Gate Conditions

- Every scenario from the design doc has at least 1 Normal + 1 data variant test case
- Every exception branch has a corresponding Exception test case
- Every boundary condition has a corresponding Boundary test case
- At least 1 CHAIN test case covering all P0 scenarios
- All test cases have DB verification SQL
- Test base data SQL is idempotent (DELETE + INSERT or ON CONFLICT)
- No test case has empty operation steps or missing expected responses


