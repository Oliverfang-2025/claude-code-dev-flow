# Phase 05 — Worktree Setup

> Trigger: `/dev-flow:worktree` or automatic after implementation plan.

## Objective

Create an isolated git worktree for development, set up the environment, and switch the session into it.

## Pre-conditions

- Phase 4 (plan) completed
- Implementation plan available at path recorded in flow-state
- Working directory is a git repository

## Step-by-Step Instructions

### Step 1: Read Plan — Extract Feature Info

1. Read the implementation plan document
2. Extract the feature name / short description
3. Generate branch name: `feature/{YYYYMMDD}-{short-description}`
   - Use today's date
   - Short description: kebab-case, max 40 characters
   - Example: `feature/20260424-wafer-warehouse-receipt`

### Step 2: Create Worktree

Follow the project convention from CLAUDE.md:

- **Branch**: `feature/{YYYYMMDD}-{short-description}`
- **Directory**: `../yxjs-cim01-wt/{branch-name}`

Use the `EnterWorktree` tool with the generated `name` parameter.

Verify:
- Branch was created from current HEAD (not stale)
- Worktree directory exists and contains the project files
- `.gitignore` is properly inherited

### Step 3: Environment Setup

**Frontend dependencies**:
```bash
cd ktg-mes-ui && npm install
```

**Backend verification** (follow CLAUDE.md mandatory rules):

1. **Kill old Java process first** (mandatory per CLAUDE.md):
   ```bash
   tasklist //FI "IMAGENAME eq java.exe"
   # If found: taskkill //F //PID <pid>
   ```

2. **Compile** (mandatory: `clean install`, not just `compile`):
   ```bash
   mvn clean install -DskipTests
   ```

3. **Verify compilation succeeds** — if it fails, do NOT proceed. The worktree must start from a clean build.

### Step 4: Record Worktree Path in Flow-State

Update the flow-state file:
- Record branch name
- Record worktree directory path
- Record environment setup status (npm install / mvn build result)

```
### Phase 5: Worktree
- branch: feature/{YYYYMMDD}-{short-description}
- worktree-path: ../yxjs-cim01-wt/{branch-name}
- npm-install: {success|failed}
- mvn-build: {success|failed}
```

### Step 5: Switch Session to Worktree

The session should now be operating inside the worktree directory. All subsequent file operations (Phase 6-10) will target the worktree.

Confirm:
- Current working directory is the worktree path
- Git branch in worktree matches the new feature branch
- Any files read/written go to the worktree, not the main workspace

### Step 6: Update Flow State

- Phase 5 status: `completed`
- Record worktree path and branch name

### Step 7: Prompt User

```
Worktree 已创建并切换，建议下一步: /dev-flow:implement
```

## Error Handling

| Condition                     | Action                                                            |
|-------------------------------|-------------------------------------------------------------------|
| Branch name already exists    | Append `-v2`, `-v3`, etc. and retry                              |
| Worktree directory occupied   | Clean up or use alternative path, confirm with user              |
| npm install fails             | Check `package.json`, try `npm cache clean --force && npm install` |
| Maven build fails             | Check `pom.xml`, verify Java version. Do NOT proceed until fixed  |
| EnterWorktree tool fails      | Fall back to manual `git worktree add` command                    |

## Gate Conditions

- Worktree created and accessible
- Session switched to worktree directory
- `npm install` completed successfully
- `mvn clean install -DskipTests` completed successfully
- Git branch in worktree is the new feature branch
- Flow-state updated with worktree path and branch name
