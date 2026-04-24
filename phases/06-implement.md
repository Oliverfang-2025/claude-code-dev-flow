# Phase 06 — Implementation

> Trigger: `/dev-flow:implement` or automatic after worktree setup.

## Objective

Execute all code changes from the implementation plan in the correct order, with compile verification after each module.

## Pre-conditions

- Phase 4 (plan) completed
- Phase 5 (worktree) completed — session is inside worktree
- Implementation plan available at path recorded in flow-state
- Environment builds cleanly (verified in Phase 5)

## Step-by-Step Instructions

### Step 1: Load Full Context

Read both documents:
1. **Design document** — full business context, API contracts, data models, frontend wireframes
2. **Implementation plan** — ordered task list with file paths

Keep both in context for the entire implementation phase.

### Step 2: Execute Tasks in Plan Order

Follow the dependency order strictly:

```
DDL Scripts → Domain → Mapper XML → Mapper Java → Service → ServiceImpl → Controller → API Files → Vue Pages → Route Config
```

For each task:

1. **Mark in_progress** in the plan document (checkbox)
2. **Execute** the code changes:
   - New files: create with correct package/path, imports, annotations
   - Modified files: edit with minimal, targeted changes
   - Follow project conventions (naming, annotation order, import grouping)
3. **Verify** after each logical group:
   - After Domain entities: check field types match DB columns
   - After Mapper XML: check SQL syntax, parameter references
   - After Service: check interface/impl consistency
   - After Controller: check endpoint paths, annotations
4. **Compile check after each module**:
   ```bash
   # Kill old Java process first (CLAUDE.md mandatory)
   tasklist //FI "IMAGENAME eq java.exe" && taskkill //F //PID <pid>

   mvn clean install -DskipTests
   ```
5. **Mark completed** in the plan document

### Step 3: DDL Scripts First

Execute DDL scripts in order:

1. **Create tables**: `sql/upgrade/{YYYYMMDD}/01_create_table_*.sql`
   - Execute on local DB to verify syntax
   - Confirm tables created: `\dt {table_name}`

2. **Seed data**: `sql/upgrade/{YYYYMMDD}/02_seed_data.sql`
   - Execute on local DB
   - Verify menu entries visible in system
   - Verify dict data queryable

3. **Indexes**: `sql/upgrade/{YYYYMMDD}/03_indexes.sql`
   - Execute on local DB
   - Verify indexes: `\di {index_name}`

### Step 4: Backend Implementation Order

Execute in this exact order (each step depends on the previous):

| Order | Layer          | Files                                      |
|-------|----------------|--------------------------------------------|
| 1     | Domain         | `domain/{ClassName}.java`                  |
| 2     | Mapper XML     | `mapper/{module}/{ClassName}Mapper.xml`    |
| 3     | Mapper Java    | `mapper/{ClassName}Mapper.java`            |
| 4     | Service        | `service/I{ClassName}Service.java`         |
| 5     | ServiceImpl    | `service/impl/{ClassName}ServiceImpl.java` |
| 6     | Controller     | `controller/{ClassName}Controller.java`    |

After completing all 6 layers for a module:
```bash
mvn clean install -DskipTests
```

**On compile failure: Stop-and-replan.**
- Read the error message carefully
- Identify the root cause (missing import, wrong type, annotation error)
- Fix the specific issue
- Re-compile
- Do NOT continue to next module until current module compiles cleanly

### Step 5: Frontend Implementation Order

Execute in this order:

| Order | Layer              | Files                                    |
|-------|--------------------|------------------------------------------|
| 1     | API files          | `src/api/{module}/{name}.js`             |
| 2     | List page          | `src/views/{module}/{name}/index.vue`    |
| 3     | Dialog components  | `src/views/{module}/{name}/components/`  |
| 4     | Route config       | Update router if new top-level page      |

Frontend verification:
- Check all API paths match Controller endpoints
- Check all `v-hasPermi` directives match `sys_menu` entries
- Check component imports resolve correctly

### Step 6: Full Compile Verification

After ALL tasks are complete:

```bash
# Kill old Java process first (mandatory)
tasklist //FI "IMAGENAME eq java.exe" && taskkill //F //PID <pid>

# Full clean build
mvn clean install -DskipTests
```

This must succeed with zero errors. Warnings are acceptable but should be noted.

### Step 7: Update Flow State

- Phase 6 status: `completed`
- Record: total tasks executed, any compile issues encountered and resolved
- Update plan document: all checkboxes marked

### Step 8: Auto-Trigger Phase 07

After implementation completes successfully, **automatically proceed to Phase 07 (code-review)** without waiting for user input.

## Error Handling

| Condition                     | Action                                                            |
|-------------------------------|-------------------------------------------------------------------|
| Compile failure               | Stop-and-replan. Read error, fix root cause, recompile. Do NOT push through. |
| File not found (anti-hallucination) | Re-verify path. If file doesn't exist, check if it should be created (new file) or if path is wrong (bug in plan). |
| Import resolution failure     | Check actual package structure. Fix import path.                  |
| MyBatis XML error             | Check namespace matches Mapper Java interface. Check parameter types. |
| Missing dependency            | Check pom.xml. If new dependency needed, add it and recompile.   |

## Gate Conditions

- All tasks from the plan executed (no skipped tasks)
- `mvn clean install -DskipTests` passes with zero errors
- All DDL scripts executed successfully on local DB
- All new files created in correct package paths
- All modified files have minimal, targeted changes
- No placeholder code (no TODO, FIXME, or stub implementations)
