# Phase 04 — Implementation Plan

> Trigger: `/dev-flow:plan` or automatic after test document generation.

## Objective

Generate a detailed implementation plan with task-level granularity, verified file references, dependency ordering, and DDL script paths.

## Pre-conditions

- Phase 1 (design) completed
- Phase 2 (review) completed
- Phase 3 (test-doc) completed
- Design document and test document available

## Step-by-Step Instructions

### Step 1: Extract Design Scope

Read the design document and extract:

- **Change scope** (Chapter 12: Change Impact Analysis) — all affected files
- **Package structure** (Chapter 10: Backend Layers) — domain, mapper, service, controller paths
- **Frontend pages** (Chapter 11: Frontend Pages) — Vue components, API files, routes
- **Priority ordering** (Chapter 8: Priority & Version) — P0/P1/P2 feature grouping
- **DB scripts** (Chapter 13: DB Scripts) — tables, seed data, indexes

### Step 2: Anti-Hallucination Verification

**Before writing any file reference in the plan, verify it exists:**

1. **File existence** — `Glob` each file path that will be modified:
   ```
   Glob: ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/**/*.java
   Glob: ktg-mes-ui/src/views/{module}/**/*.vue
   Glob: ktg-mes/ktg-mes/src/main/resources/mapper/{module}/**/*.xml
   ```

2. **Import paths** — `Read` files to confirm actual package structure:
   ```
   Read: {existing_file.java} → verify import paths match
   ```

3. **Callers of modified classes** — `Grep` to find all callers:
   ```
   Grep: "ClassName" → confirm no unexpected callers
   ```

4. **New files** — confirm parent directory exists:
   ```
   Glob: ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/ → directory exists
   ```

**If any verification fails: Stop-and-replan.** Do NOT proceed with incorrect paths.

### Step 3: Split Tasks by Priority

Group tasks in order: P0 first, then P1, then P2.

Each task must be **2-5 minutes of work** granularity. Format:

```markdown
## P0 Tasks (Must Have)

### Task 1: Create Domain Entity
- [ ] Create `{ClassName}.java` with fields: {field list}
  - 涉及文件: `ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/domain/{ClassName}.java`

### Task 2: Create Mapper XML
- [ ] Create `{ClassName}Mapper.xml` with queries: {query list}
  - 涉及文件: `ktg-mes/ktg-mes/src/main/resources/mapper/{module}/{ClassName}Mapper.xml`

### Task 3: Create Mapper Interface
- [ ] Create `{ClassName}Mapper.java` with methods: {method list}
  - 涉及文件: `ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/mapper/{ClassName}Mapper.java`

### Task 4: Create Service Interface + Impl
- [ ] Create `{ClassName}Service.java` and `{ClassName}ServiceImpl.java`
  - 涉及文件: `ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/service/{ClassName}Service.java`
  - 涉及文件: `ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/service/impl/{ClassName}ServiceImpl.java`

### Task 5: Create Controller
- [ ] Create `{ClassName}Controller.java` with endpoints: {endpoint list}
  - 涉及文件: `ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/controller/{ClassName}Controller.java`
```

### Step 4: DDL Scripts Section

List all database changes separately:

```markdown
## DDL Scripts

### Script: ktg-mes/sql/upgrade/{YYYYMMDD}/01_create_table_{name}.sql
- [ ] CREATE TABLE IF NOT EXISTS `{table_name}` (...)
- [ ] All columns with types, constraints, defaults
- [ ] Idempotent: IF NOT EXISTS

### Script: ktg-mes/sql/upgrade/{YYYYMMDD}/02_seed_data.sql
- [ ] INSERT sys_menu entries for new pages/buttons
- [ ] INSERT sys_dict_type / sys_dict_data for new dropdowns
- [ ] Idempotent: DELETE + INSERT or ON CONFLICT

### Script: ktg-mes/sql/upgrade/{YYYYMMDD}/03_indexes.sql
- [ ] CREATE INDEX IF NOT EXISTS on frequently queried columns
- [ ] Idempotent: IF NOT EXISTS
```

### Step 5: Define Task Dependencies

Specify execution order and dependencies:

```
## Task Dependencies

DDL Scripts → Domain Entities → Mapper XML → Mapper Java → Service Interface → ServiceImpl → Controller → API Files → Vue Pages → Route Config

### Dependency Graph:
DDL ──────┐
           ├──→ Domain ──→ Mapper XML ──→ Mapper Java ──→ Service ──→ ServiceImpl ──→ Controller
Seed Data ┘                                                               │
                                                                          ├──→ API Files ──→ Vue Pages ──→ Route Config
                                                                          │
Menu Data ────────────────────────────────────────────────────────────────┘
```

### Step 6: Save Implementation Plan

Save to: `PLAN/YYYYMMDD_NN_xxx-plan.md`

Document structure:
1. Overview (scope summary, estimated task count)
2. DDL Scripts (with file paths)
3. P0 Tasks (with file paths and dependency markers)
4. P1 Tasks (with file paths)
5. P2 Tasks (with file paths)
6. Task Dependency Graph
7. Risk Notes (files with high coupling, complex migrations)

### Step 7: Update Flow State

Update the flow-state file:
- Phase 4 status: `completed`
- Record plan-doc path
- Record total task count

### Step 8: Prompt User

```
实施计划已完成，建议下一步: /dev-flow:worktree
```

## Gate Conditions

- Every referenced file path verified to exist (or confirmed as new with correct parent directory)
- Every import path verified against actual package structure
- Every modified class has its callers identified via Grep
- DDL scripts are idempotent (IF NOT EXISTS / ON CONFLICT)
- Task dependency order follows: DDL → Domain → Mapper → Service → Controller → Vue
- No task has a missing file path
- Estimated time per task is 2-5 minutes (split larger tasks)
