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
- **领域 gates 启用时 CHAIN 升级**：除顺序跑 P0 场景外，读取已启用 `patterns/<domain>/gates.md` 的 `Route Rules` / `Redline Tests`，补充该领域要求的追溯、数量守恒、审计、合规或协议链路用例。

> 用例执行归属（v3.1）：UNIT → `config.build.unit_test`（gates unit-tests checker，delivery/push 自动执行）；CHAIN/集成 → `config.build.integration_test` 或 E2E（phase 09）；N/E/B → E2E（phase 09）。

**Unit (UNIT)** — Service / domain 核心方法:
- 新增或修改的核心 Service/domain/use-case 方法至少 1 个 happy path 单测
- 状态流转、权限、参数校验、并发冲突、异常分支至少 1 个 exception/boundary 单测
- 标明 mock/stub 边界，不依赖真实外部 API/MQ/定时任务
- 覆盖率目标引用 `verifiers/unit-coverage.md`，默认核心方法行覆盖率 >= 60%

### 用例分级（领域 gates 启用时增 P0-业务红线）

> 强领域项目启用 `patterns/<domain>/gates.md` 且声明 redline tests 时，在 P0 之上新增 `P0-业务红线` 标记；通用项目保持 P0/P1/P2 不变。

| 级别 | 定义 | 失败影响 |
|------|------|---------|
| `P0` | 主链路阻断用例 | 任一失败则全流程 FAIL |
| `P0-业务红线`（领域 gate 启用时） | 由 `patterns/<domain>/gates.md` 声明的追溯、状态、审计、数量、合规或协议红线 | **任一失败即全流程 FAIL，不受 P0 通过率稀释** |
| `P1` | 重要支撑能力 | 允许失败但需记录风险，不得破坏数据链 |
| `P2` | 可用性回归 | 可记 warning，不阻断主链 |

> P0-业务红线是 P0 的子集但优先级最高：即使其他 P0 全过，只要任一红线用例 FAIL，整个 E2E Gate 阻断（不降级为 warning）。

### Step 4: Write Each Test Case

Each test case must include:

**可证伪性三问（v3.2 起，每个用例写完自检；答不上来的用例不算数）**：

1. **哪个生产变更会让这个用例失败？**——说不出来的用例是"常量断言"（可能失败却什么都不保护），删掉重写
2. **期望值独立推导了吗？**——期望值必须来自独立真值（已知字面量/手算例子/spec 原文），禁止用与实现相同的逻辑重算一遍（tautological：构造性通过，测了个寂寞）
3. **断言的是行为还是文本？**——可观察对象永远是行为（API 响应字段/DB 行/状态流转），不是响应里的某段字符串恰好出现（string-presence 会伪造可证伪性）

```markdown
### TC-S{scenario_nn}-{type}-{nnn}: {title}

**Type**: {N|E|B|CHAIN|UNIT}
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
- Unit tests: `TC-UNIT-{module}-{NNN}`

Examples: `TC-S01-N-001`, `TC-S01-E-001`, `TC-S02-B-001`, `TC-CHAIN-001`, `TC-UNIT-order-001`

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
| TC-UNIT-order-001 | OrderService | UNIT | approve happy path + invalid state | P0 | pending |

**Totals**: {N} Normal, {N} Exception, {N} Boundary, {N} Chain, {N} Unit = {Total} test cases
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
- 新增/修改的核心 Service/domain/use-case 方法有 TC-UNIT 单测用例
- All test cases have DB verification SQL
- Test base data SQL is idempotent (DELETE + INSERT or ON CONFLICT)
- No test case has empty operation steps or missing expected responses


