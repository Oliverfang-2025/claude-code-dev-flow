# Multi-Platform Plugin Restructuring Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restructure claude-dev-flow from a Claude Code-only skill into a multi-platform plugin supporting 6 platforms (Claude Code, Codex, Cursor, Gemini CLI, OpenCode, Copilot CLI) with 15 independent sub-skills and self-contained superpowers methodology.

**Architecture:** Single-repo multi-platform plugin. Each platform gets a plugin.json registration file; shared phase/prompt/verifier content lives in the existing `phases/`, `prompts/`, `verifiers/` directories. New `skills/` directory holds 15 SKILL.md files (1 router + 1 guide + 13 phase sub-skills). Superpowers skill content is incrementally merged into corresponding sub-skills, eliminating runtime dependency on the superpowers plugin.

**Tech Stack:** Markdown-only project (no source code). Version managed via npm package.json + bump-version.sh.

---

## File Structure

### New files to create (~35)

| # | File | Responsibility |
|---|------|----------------|
| 1 | `.claude-plugin/plugin.json` | Claude Code plugin registration |
| 2 | `.codex-plugin/plugin.json` | Codex plugin registration |
| 3 | `.cursor-plugin/plugin.json` | Cursor plugin registration |
| 4 | `gemini-extension.json` | Gemini CLI plugin registration |
| 5 | `.opencode/INSTALL.md` | OpenCode installation instructions |
| 6 | `.github/copilot-instructions.md` | Copilot CLI entry point |
| 7 | `.version-bump.json` | Version sync configuration |
| 8 | `hooks/hooks-cursor.json` | Cursor hooks |
| 9 | `GEMINI.md` | Gemini CLI context entry |
| 10 | `AGENTS.md` | Codex context entry |
| 11 | `scripts/bump-version.sh` | Version bump script |
| 12 | `skills/using-dev-flow/SKILL.md` | Boot guide skill |
| 13 | `skills/using-dev-flow/references/codex-tools.md` | Codex tool mapping |
| 14 | `skills/using-dev-flow/references/copilot-tools.md` | Copilot tool mapping |
| 15 | `skills/using-dev-flow/references/gemini-tools.md` | Gemini tool mapping |
| 16 | `skills/dev-flow/SKILL.md` | Router skill (flow-state + presets) |
| 17 | `skills/dev-flow-design/SKILL.md` | Phase 01 |
| 18 | `skills/dev-flow-review/SKILL.md` | Phase 02 |
| 19 | `skills/dev-flow-test-doc/SKILL.md` | Phase 03 |
| 20 | `skills/dev-flow-plan/SKILL.md` | Phase 04 |
| 21 | `skills/dev-flow-worktree/SKILL.md` | Phase 05 |
| 22 | `skills/dev-flow-implement/SKILL.md` | Phase 06 |
| 23 | `skills/dev-flow-code-review/SKILL.md` | Phase 07 |
| 24 | `skills/dev-flow-e2e/SKILL.md` | Phase 08 |
| 25 | `skills/dev-flow-e2e/templates/*.tmpl` | E2E test templates (5 files) |
| 26 | `skills/dev-flow-verify/SKILL.md` | Phase 08b |
| 27 | `skills/dev-flow-merge-verify/SKILL.md` | Phase 09 |
| 28 | `skills/dev-flow-commit/SKILL.md` | Phase 10 |
| 29 | `skills/dev-flow-update/SKILL.md` | Phase 11 |
| 30 | `skills/dev-flow-submit-learnings/SKILL.md` | Phase 12 |

### Files to modify (~10)

| # | File | Change |
|---|------|--------|
| 1 | `CLAUDE.md` | Rewrite to @-reference using-dev-flow/SKILL.md |
| 2 | `package.json` | Bump to 2.0.0, update description |
| 3 | `phases/_common.md` | Add platform adaptation section + embed verification-before-completion + systematic-debugging |
| 4 | `phases/05-worktree.md` | Already has Step 0 environment detection (verify) |
| 5 | `phases/06-implement.md` | Add graph tool degradation annotations + TDD section |
| 6 | `phases/07-code-review.md` | Skill() 鈫?conditional branch |
| 7 | `phases/08-e2e.md` | Skill() 鈫?conditional branch |
| 8 | `phases/08b-verify.md` | AskUserQuestion 鈫?conditional branch |
| 9 | `phases/09-merge-verify.md` | Skill() 鈫?conditional branch |
| 10 | `phases/10-commit.md` | AskUserQuestion 鈫?conditional branch |
| 11 | `phases/12-submit-learnings.md` | AskUserQuestion 鈫?conditional branch |

### Files to delete (~3 directories + files)

| # | Path | Reason |
|---|------|--------|
| 1 | `commands/` | Logic merged into sub-skills |
| 2 | `codex/` | Merged into skills/ + .codex-plugin/ |
| 3 | `SKILL.md` (root) | Refactored to skills/dev-flow/SKILL.md |
| 4 | `verifiers/e2e.md` | Merged into skills/dev-flow-e2e/ |
| 5 | `helpers/e2e-playwright-patterns.md` | Merged into skills/dev-flow-e2e/ |

---

## Task 1: Create Directory Structure

**Files:**
- Create: directories only

- [ ] **Step 1: Create all skill directories**

```bash
mkdir -p skills/using-dev-flow/references
mkdir -p skills/dev-flow
mkdir -p skills/dev-flow-design
mkdir -p skills/dev-flow-review
mkdir -p skills/dev-flow-test-doc
mkdir -p skills/dev-flow-plan
mkdir -p skills/dev-flow-worktree
mkdir -p skills/dev-flow-implement
mkdir -p skills/dev-flow-code-review
mkdir -p skills/dev-flow-e2e/templates
mkdir -p skills/dev-flow-verify
mkdir -p skills/dev-flow-merge-verify
mkdir -p skills/dev-flow-commit
mkdir -p skills/dev-flow-update
mkdir -p skills/dev-flow-submit-learnings
mkdir -p .claude-plugin
mkdir -p .codex-plugin
mkdir -p .cursor-plugin
mkdir -p .opencode
mkdir -p .github
mkdir -p hooks
```

- [ ] **Step 2: Verify directories exist**

```bash
ls -d skills/*/ skills/using-dev-flow/references/ .claude-plugin/ .codex-plugin/ .cursor-plugin/ .opencode/ .github/ hooks/
```

Expected: All directories listed without error.

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "chore: create directory structure for v2.0 multi-platform plugin"
```

---

## Task 2: Create Platform Plugin Registration Files

**Files:**
- Create: `.claude-plugin/plugin.json`
- Create: `.codex-plugin/plugin.json`
- Create: `.cursor-plugin/plugin.json`
- Create: `gemini-extension.json`

- [ ] **Step 1: Create .claude-plugin/plugin.json**

```json
{
  "name": "dev-flow",
  "version": "2.0.0",
  "description": "13-phase orchestrated dev workflow from design to commit. Self-contained with superpowers methodology built in.",
  "author": { "name": "oneHealer", "url": "https://gitee.com/oneHealer/claude-code-dev-flow" },
  "homepage": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "repository": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "license": "MIT",
  "keywords": ["dev-flow", "workflow", "design", "code-review", "e2e", "commit", "brainstorming", "planning", "tdd", "debugging"],
  "skills": "./skills/",
  "interface": {
    "displayName": "Dev-Flow",
    "shortDescription": "Orchestrated dev workflow from design to commit",
    "longDescription": "Self-contained development pipeline merging superpowers methodology with 13-phase orchestration. Includes brainstorming, TDD, systematic debugging, code review, E2E testing, and atomic commits.",
    "category": "Coding",
    "capabilities": ["Interactive", "Read", "Write"],
    "defaultPrompt": ["I want to build a new feature", "甯垜寮€鍙戜竴涓柊鍔熻兘", "淇釜 bug", "浠庤璁″紑濮?, "瀹屾暣娴佺▼"],
    "websiteURL": "https://gitee.com/oneHealer/claude-code-dev-flow",
    "brandColor": "#4CAF50",
    "logo": "./assets/dev-flow-icon.png"
  }
}
```

- [ ] **Step 2: Create .codex-plugin/plugin.json**

```json
{
  "name": "dev-flow",
  "version": "2.0.0",
  "description": "13-phase orchestrated dev workflow from design to commit. Self-contained with superpowers methodology built in.",
  "author": { "name": "oneHealer", "url": "https://gitee.com/oneHealer/claude-code-dev-flow" },
  "homepage": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "repository": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "license": "MIT",
  "keywords": ["dev-flow", "workflow", "design", "code-review", "e2e", "commit"],
  "skills": "./skills/",
  "interface": {
    "displayName": "Dev-Flow",
    "shortDescription": "Orchestrated dev workflow from design to commit",
    "longDescription": "Self-contained development pipeline merging superpowers methodology with 13-phase orchestration. Includes brainstorming, TDD, systematic debugging, code review, E2E testing, and atomic commits.",
    "category": "Coding",
    "capabilities": ["Interactive", "Read", "Write"],
    "defaultPrompt": ["I want to build a new feature", "甯垜寮€鍙戜竴涓柊鍔熻兘", "淇釜 bug", "浠庤璁″紑濮?, "瀹屾暣娴佺▼"]
  }
}
```

- [ ] **Step 3: Create .cursor-plugin/plugin.json**

```json
{
  "name": "dev-flow",
  "displayName": "Dev-Flow",
  "description": "13-phase orchestrated dev workflow from design to commit",
  "version": "2.0.0",
  "author": { "name": "oneHealer", "url": "https://gitee.com/oneHealer/claude-code-dev-flow" },
  "homepage": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "repository": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "license": "MIT",
  "keywords": ["dev-flow", "workflow", "design", "code-review", "e2e"],
  "skills": "./skills/",
  "agents": "./agents/",
  "hooks": "./hooks/hooks-cursor.json"
}
```

- [ ] **Step 4: Create gemini-extension.json**

```json
{
  "name": "dev-flow",
  "description": "13-phase orchestrated dev workflow with built-in superpowers methodology",
  "version": "2.0.0",
  "contextFileName": "GEMINI.md"
}
```

- [ ] **Step 5: Verify all plugin files are valid JSON**

```bash
for f in .claude-plugin/plugin.json .codex-plugin/plugin.json .cursor-plugin/plugin.json gemini-extension.json; do
  python -m json.tool "$f" > /dev/null && echo "OK: $f" || echo "FAIL: $f"
done
```

Expected: All 4 files show OK.

- [ ] **Step 6: Commit**

```bash
git add .claude-plugin/ .codex-plugin/ .cursor-plugin/ gemini-extension.json
git commit -m "feat: add platform plugin registration files (Claude/Codex/Cursor/Gemini)"
```

---

## Task 3: Create Platform Entry Files

**Files:**
- Create: `.opencode/INSTALL.md`
- Create: `.github/copilot-instructions.md`
- Create: `hooks/hooks-cursor.json`

- [ ] **Step 1: Create .opencode/INSTALL.md**

```markdown
# OpenCode Installation

Add to your `opencode.json`:

```json
{
  "plugin": ["dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git"]
}
```

Or install via CLI:

```bash
opencode plugin add dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git
```
```

- [ ] **Step 2: Create .github/copilot-instructions.md**

```markdown
@./skills/using-dev-flow/SKILL.md
@./skills/using-dev-flow/references/copilot-tools.md
```

- [ ] **Step 3: Create hooks/hooks-cursor.json**

```json
{
  "hooks": {
    "pre-commit": "echo 'Dev-Flow: Running pre-commit checks...'",
    "post-commit": "echo 'Dev-Flow: Commit recorded.'"
  }
}
```

- [ ] **Step 4: Commit**

```bash
git add .opencode/ .github/ hooks/
git commit -m "feat: add OpenCode, Copilot, and Cursor hook entry files"
```

---

## Task 4: Update Package.json and Create Version Config

**Files:**
- Modify: `package.json`
- Create: `.version-bump.json`

- [ ] **Step 1: Update package.json to v2.0.0**

Change version to "2.0.0" and update description:

```json
{
  "name": "claude-code-dev-flow",
  "version": "2.0.0",
  "description": "Multi-platform orchestrated dev workflow plugin 鈥?Claude Code / Codex / Cursor / Gemini CLI / Copilot CLI / OpenCode. 13-phase with built-in superpowers methodology.",
  "scripts": {
    "install-skill": "bash scripts/install.sh",
    "install-skill-win": "powershell -ExecutionPolicy Bypass -File scripts/install.ps1",
    "doctor": "bash scripts/doctor.sh",
    "version": "bash scripts/bump-version.sh"
  },
  "keywords": [
    "claude-code",
    "codex",
    "cursor",
    "gemini-cli",
    "copilot-cli",
    "skill",
    "dev-flow",
    "workflow",
    "orchestration",
    "code-review",
    "e2e",
    "brainstorming",
    "tdd"
  ],
  "author": "oneHealer",
  "license": "MIT",
  "repository": {
    "type": "git",
    "url": "https://gitee.com/oneHealer/claude-code-dev-flow.git"
  },
  "homepage": "https://gitee.com/oneHealer/claude-code-dev-flow#readme"
}
```

- [ ] **Step 2: Create .version-bump.json**

```json
{
  "currentVersion": "2.0.0",
  "files": [
    { "path": "package.json", "field": "version" },
    { "path": ".claude-plugin/plugin.json", "field": "version" },
    { "path": ".codex-plugin/plugin.json", "field": "version" },
    { "path": ".cursor-plugin/plugin.json", "field": "version" },
    { "path": "gemini-extension.json", "field": "version" },
    { "path": "skills/dev-flow/SKILL.md", "field": "version", "linePattern": "^version:" },
    { "path": "skills/using-dev-flow/SKILL.md", "field": "version", "linePattern": "^version:" }
  ],
  "audit": {
    "exclude": [".git/", "node_modules/", "docs/", "assets/"]
  }
}
```

- [ ] **Step 3: Verify package.json is valid JSON**

```bash
python -m json.tool package.json > /dev/null && echo "OK" || echo "FAIL"
python -m json.tool .version-bump.json > /dev/null && echo "OK" || echo "FAIL"
```

- [ ] **Step 4: Commit**

```bash
git add package.json .version-bump.json
git commit -m "chore: bump to v2.0.0 + add .version-bump.json for multi-file version sync"
```

---

## Task 5: Rewrite CLAUDE.md + Create GEMINI.md + AGENTS.md

**Files:**
- Rewrite: `CLAUDE.md`
- Create: `GEMINI.md`
- Create: `AGENTS.md`

- [ ] **Step 1: Rewrite CLAUDE.md to @-reference the using-dev-flow skill**

The new CLAUDE.md replaces the current project-specific instructions with a plugin-style reference:

```markdown
# CLAUDE.md

@./skills/using-dev-flow/SKILL.md
```

- [ ] **Step 2: Create GEMINI.md**

```markdown
# GEMINI.md

@./skills/using-dev-flow/SKILL.md
@./skills/using-dev-flow/references/gemini-tools.md
```

- [ ] **Step 3: Create AGENTS.md**

```markdown
# AGENTS.md

@./skills/using-dev-flow/SKILL.md
@./skills/using-dev-flow/references/codex-tools.md
```

- [ ] **Step 4: Commit**

```bash
git add CLAUDE.md GEMINI.md AGENTS.md
git commit -m "feat: rewrite CLAUDE.md as plugin entry + add GEMINI.md + AGENTS.md"
```

---

## Task 6: Create using-dev-flow Guide Skill

**Files:**
- Create: `skills/using-dev-flow/SKILL.md`
- Create: `skills/using-dev-flow/references/codex-tools.md`
- Create: `skills/using-dev-flow/references/copilot-tools.md`
- Create: `skills/using-dev-flow/references/gemini-tools.md`

This is the boot guide skill 鈥?modeled after superpowers:using-superpowers. It teaches the AI when and how to use each sub-skill.

- [ ] **Step 1: Create skills/using-dev-flow/SKILL.md**

Content: Boot guide with platform detection, trigger rules, skill priority table, preset routing, and platform tool mapping. See spec 搂using-dev-flow for structure. Key sections:
- Frontmatter with name/description/version
- Platform detection (load references/{platform}-tools.md)
- 1% trigger rule
- Skill priority table (process skills first, implementation second)
- Three-tier preset routing explanation
- Platform tool mapping table

- [ ] **Step 2: Create skills/using-dev-flow/references/codex-tools.md**

Migrate content from existing `codex/references/platform-tools.md`, adapting to shared format. Key sections:
- Tool mapping table (Agent()鈫抯pawn_agent(), Skill()鈫扲ead file, AskUserQuestion鈫抎irect output, etc.)
- Environment detection (worktree/sandbox)
- MCP graph tool degradation
- Multi-agent configuration

- [ ] **Step 3: Create skills/using-dev-flow/references/copilot-tools.md**

Adapt codex-tools.md for Copilot CLI. Key differences:
- Tool mapping for Copilot CLI environment
- Direct shell access instead of Claude Code tools

- [ ] **Step 4: Create skills/using-dev-flow/references/gemini-tools.md**

Adapt for Gemini CLI. Key differences:
- `activate_skill` instead of `Skill`
- Gemini-specific tool equivalents

- [ ] **Step 5: Verify all files exist and have valid frontmatter**

```bash
for f in skills/using-dev-flow/SKILL.md skills/using-dev-flow/references/*.md; do
  head -5 "$f" | grep -q "^---" && echo "OK: $f" || echo "FAIL: $f"
done
```

- [ ] **Step 6: Commit**

```bash
git add skills/using-dev-flow/
git commit -m "feat: add using-dev-flow guide skill + platform tool references"
```

---

## Task 7: Create Main Router Skill (skills/dev-flow/SKILL.md)

**Files:**
- Create: `skills/dev-flow/SKILL.md`

Refactor from existing root `SKILL.md` 鈥?keeping only routing and flow-state management logic. Content source: current SKILL.md minus upstream dependency section (now self-contained). Key sections:
- Frontmatter (name: dev-flow, version: 2.0.0)
- Project config loading
- Three-tier preset routing (quick/standard/full)
- Phase speed table
- Execution flow (10 steps)
- No-param behavior
- Flow-state naming
- Special rules
- Built-in capability library reference
- No upstream skill dependencies (self-contained)

- [ ] **Step 1: Create skills/dev-flow/SKILL.md** 鈥?adapt current root SKILL.md content into the new structure, removing upstream dependency references and adding self-contained note.

- [ ] **Step 2: Verify frontmatter**

```bash
head -8 skills/dev-flow/SKILL.md
```

Expected: YAML frontmatter with name, description, version.

- [ ] **Step 3: Commit**

```bash
git add skills/dev-flow/SKILL.md
git commit -m "feat: add main router skill (skills/dev-flow/SKILL.md)"
```

---

## Task 8: Create Phase 01 Sub-Skill (dev-flow:design)

**Files:**
- Create: `skills/dev-flow-design/SKILL.md`

Merges: superpowers:brainstorming + current commands/design.md + phases/01-design.md. Two-part structure:
- Part I: Brainstorming (from superpowers)
- Part II: Design Document (from dev-flow phase 01)

- [ ] **Step 1: Create skills/dev-flow-design/SKILL.md** with unified sub-skill template structure (see spec 搂Sub-skill Unified Template). Frontmatter triggers: "闇€姹傛⒊鐞?, "璁捐", "浠庤璁″紑濮?, "design".

- [ ] **Step 2: Commit**

```bash
git add skills/dev-flow-design/
git commit -m "feat: add dev-flow:design sub-skill (Phase 01)"
```

---

## Task 9: Create Phase 02 Sub-Skill (dev-flow:review)

**Files:**
- Create: `skills/dev-flow-review/SKILL.md`

Merges: superpowers:requesting-code-review + dispatching-parallel-agents + phases/02-review.md.

- [ ] **Step 1: Create skills/dev-flow-review/SKILL.md** 鈥?4-expert parallel review of design documents. Includes parallel agent dispatch logic from superpowers:dispatching-parallel-agents.

- [ ] **Step 2: Commit**

```bash
git add skills/dev-flow-review/
git commit -m "feat: add dev-flow:review sub-skill (Phase 02)"
```

---

## Task 10: Create Phase 03 Sub-Skill (dev-flow:test-doc)

**Files:**
- Create: `skills/dev-flow-test-doc/SKILL.md`

Source: commands/test-doc.md + phases/03-test-doc.md. No superpowers merge needed.

- [ ] **Step 1: Create skills/dev-flow-test-doc/SKILL.md**

- [ ] **Step 2: Commit**

```bash
git add skills/dev-flow-test-doc/
git commit -m "feat: add dev-flow:test-doc sub-skill (Phase 03)"
```

---

## Task 11: Create Phase 04 Sub-Skill (dev-flow:plan)

**Files:**
- Create: `skills/dev-flow-plan/SKILL.md`

Merges: superpowers:writing-plans + phases/04-plan.md. Embeds writing-plans methodology with dev-flow anti-hallucination verification.

- [ ] **Step 1: Create skills/dev-flow-plan/SKILL.md**

- [ ] **Step 2: Commit**

```bash
git add skills/dev-flow-plan/
git commit -m "feat: add dev-flow:plan sub-skill (Phase 04)"
```

---

## Task 12: Create Phase 05 Sub-Skill (dev-flow:worktree)

**Files:**
- Create: `skills/dev-flow-worktree/SKILL.md`

Merges: superpowers:using-git-worktrees + phases/05-worktree.md.

- [ ] **Step 1: Create skills/dev-flow-worktree/SKILL.md** 鈥?includes environment detection (Step 0 already in phases/05-worktree.md), worktree creation, environment setup.

- [ ] **Step 2: Commit**

```bash
git add skills/dev-flow-worktree/
git commit -m "feat: add dev-flow:worktree sub-skill (Phase 05)"
```

---

## Task 13: Create Phase 06 Sub-Skill (dev-flow:implement)

**Files:**
- Create: `skills/dev-flow-implement/SKILL.md`

Merges: superpowers:executing-plans + subagent-driven-development + test-driven-development + phases/06-implement.md. Largest merge (3 superpowers skills).

- [ ] **Step 1: Create skills/dev-flow-implement/SKILL.md** 鈥?embed TDD workflow from superpowers, subagent-driven development patterns, and the executing-plans methodology.

- [ ] **Step 2: Commit**

```bash
git add skills/dev-flow-implement/
git commit -m "feat: add dev-flow:implement sub-skill (Phase 06)"
```

---

## Task 14: Create Phase 07 Sub-Skill (dev-flow:code-review)

**Files:**
- Create: `skills/dev-flow-code-review/SKILL.md`

Merges: superpowers:requesting-code-review + dispatching-parallel-agents + receiving-code-review + phases/07-code-review.md.

- [ ] **Step 1: Create skills/dev-flow-code-review/SKILL.md** 鈥?includes parallel dispatch, auto-fix loop, receiving-code-review methodology.

- [ ] **Step 2: Commit**

```bash
git add skills/dev-flow-code-review/
git commit -m "feat: add dev-flow:code-review sub-skill (Phase 07)"
```

---

## Task 15: Create Phase 08 Sub-Skill (dev-flow:e2e)

**Files:**
- Create: `skills/dev-flow-e2e/SKILL.md`
- Create: `skills/dev-flow-e2e/templates/*.tmpl` (5 template files)

Merges: e2e-test SKILL.md (generalized) + phases/08-e2e.md + verifiers/e2e.md. Generalize MES hardcoded values to {{config.*}} placeholders.

- [ ] **Step 1: Create skills/dev-flow-e2e/SKILL.md** 鈥?generalized from e2e-test SKILL.md, with {{config.*}} placeholders replacing MES hardcoded values.

- [ ] **Step 2: Create E2E template files** under `skills/dev-flow-e2e/templates/`:
  - `spec.js.tmpl` 鈥?Playwright test script template
  - `api-chain.spec.js.tmpl` 鈥?API chain test template
  - `test-plan.md.tmpl` 鈥?Test plan template
  - `business-flow.md.tmpl` 鈥?Business flow template
  - `operations-manual.md.tmpl` 鈥?Operations manual template

- [ ] **Step 3: Commit**

```bash
git add skills/dev-flow-e2e/
git commit -m "feat: add dev-flow:e2e sub-skill with templates (Phase 08)"
```

---

## Task 16: Create Phase 08b-12 Sub-Skills (verify, merge-verify, commit, update, submit-learnings)

**Files:**
- Create: `skills/dev-flow-verify/SKILL.md`
- Create: `skills/dev-flow-merge-verify/SKILL.md`
- Create: `skills/dev-flow-commit/SKILL.md`
- Create: `skills/dev-flow-update/SKILL.md`
- Create: `skills/dev-flow-submit-learnings/SKILL.md`

Sources:
- verify: phases/08b-verify.md + superpowers:verification-before-completion
- merge-verify: phases/09-merge-verify.md + superpowers:finishing-a-development-branch
- commit: phases/10-commit.md + commands/commit.md
- update: phases/11-update.md + commands/update.md
- submit-learnings: phases/12-submit-learnings.md + superpowers:writing-skills (simplified)

- [ ] **Step 1: Create skills/dev-flow-verify/SKILL.md**

- [ ] **Step 2: Create skills/dev-flow-merge-verify/SKILL.md**

- [ ] **Step 3: Create skills/dev-flow-commit/SKILL.md**

- [ ] **Step 4: Create skills/dev-flow-update/SKILL.md**

- [ ] **Step 5: Create skills/dev-flow-submit-learnings/SKILL.md**

- [ ] **Step 6: Verify all 5 files have valid frontmatter**

```bash
for f in skills/dev-flow-verify/SKILL.md skills/dev-flow-merge-verify/SKILL.md skills/dev-flow-commit/SKILL.md skills/dev-flow-update/SKILL.md skills/dev-flow-submit-learnings/SKILL.md; do
  head -5 "$f" | grep -q "^---" && echo "OK: $f" || echo "FAIL: $f"
done
```

- [ ] **Step 7: Commit**

```bash
git add skills/dev-flow-verify/ skills/dev-flow-merge-verify/ skills/dev-flow-commit/ skills/dev-flow-update/ skills/dev-flow-submit-learnings/
git commit -m "feat: add remaining sub-skills (verify/merge-verify/commit/update/submit-learnings)"
```

---

## Task 17: Update Shared Layer 鈥?Platform Adaptation

**Files:**
- Modify: `phases/_common.md`
- Modify: `phases/06-implement.md`
- Modify: `phases/07-code-review.md`
- Modify: `phases/08-e2e.md`
- Modify: `phases/08b-verify.md`
- Modify: `phases/09-merge-verify.md`
- Modify: `phases/10-commit.md`
- Modify: `phases/12-submit-learnings.md`

Each file needs:
1. `Skill("superpowers:*")` calls 鈫?replaced with inline instructions (self-contained)
2. `AskUserQuestion` 鈫?conditional: "Claude Code: AskUserQuestion; other platforms: 鐩存帴杈撳嚭闂绛夊緟鍥炲"
3. `Agent()` 鈫?conditional: "Claude Code: Agent(); Codex: spawn_agent(); Gemini: 瀛?agent"
4. MCP graph tool degradation annotations where applicable

- [ ] **Step 1: Update phases/_common.md** 鈥?add 搂platform-adaptation section with unified tool substitution rules; embed verification-before-completion into 搂gate-verification; embed systematic-debugging into 搂error-handling-pattern.

- [ ] **Step 2: Update phases/06-implement.md** 鈥?add TDD section reference; annotate graph tool degradation.

- [ ] **Step 3: Update phases/07-code-review.md** 鈥?replace `Skill("superpowers:requesting-code-review")` with inline logic; annotate Agent() conditional.

- [ ] **Step 4: Update phases/08-e2e.md** 鈥?replace `Skill("e2e-test")` with inline reference; annotate platform adaptation.

- [ ] **Step 5: Update phases/08b-verify.md** 鈥?replace `AskUserQuestion` with conditional branch.

- [ ] **Step 6: Update phases/09-merge-verify.md** 鈥?replace `Skill("finishing-a-development-branch")` and `Skill("e2e-test")` with inline logic.

- [ ] **Step 7: Update phases/10-commit.md** 鈥?replace `AskUserQuestion` with conditional branch.

- [ ] **Step 8: Update phases/12-submit-learnings.md** 鈥?replace `AskUserQuestion` with conditional branch.

- [ ] **Step 9: Commit**

```bash
git add phases/
git commit -m "refactor: add platform adaptation to shared phase files (self-contained, no superpowers dependency)"
```

---

## Task 18: Create bump-version.sh

**Files:**
- Create: `scripts/bump-version.sh`

- [ ] **Step 1: Create scripts/bump-version.sh** 鈥?reads .version-bump.json, updates version across all registered files. Supports --sync-superpowers option for future use.

- [ ] **Step 2: Make executable and test dry-run**

```bash
chmod +x scripts/bump-version.sh
bash scripts/bump-version.sh --dry-run patch
```

Expected: Shows files that would be updated without making changes.

- [ ] **Step 3: Commit**

```bash
git add scripts/bump-version.sh
git commit -m "feat: add bump-version.sh for multi-file version sync"
```

---

## Task 19: Delete Obsolete Files

**Files:**
- Delete: `commands/` directory (16 files)
- Delete: `codex/` directory (3 files)
- Delete: `SKILL.md` (root)
- Delete: `verifiers/e2e.md`
- Delete: `helpers/e2e-playwright-patterns.md`

- [ ] **Step 1: Verify all content from commands/ has been migrated to skills/**

```bash
for cmd in commands/*.md; do
  phase=$(basename "$cmd" .md)
  echo "--- $phase ---"
  # Verify corresponding skill exists
  if [ -d "skills/dev-flow-$phase" ]; then
    echo "  skill: skills/dev-flow-$phase/SKILL.md"
  elif [ "$phase" = "default" ] || [ "$phase" = "quick" ] || [ "$phase" = "standard" ] || [ "$phase" = "full" ]; then
    echo "  skill: skills/dev-flow/SKILL.md (router)"
  else
    echo "  MISSING!"
  fi
done
```

Expected: No MISSING entries.

- [ ] **Step 2: Delete obsolete files**

```bash
rm -rf commands/
rm -rf codex/
rm SKILL.md
rm verifiers/e2e.md
rm helpers/e2e-playwright-patterns.md
```

- [ ] **Step 3: Verify deletions**

```bash
ls commands/ 2>&1 | grep -q "No such file" && echo "OK: commands/ removed" || echo "FAIL"
ls codex/ 2>&1 | grep -q "No such file" && echo "OK: codex/ removed" || echo "FAIL"
ls SKILL.md 2>&1 | grep -q "No such file" && echo "OK: SKILL.md removed" || echo "FAIL"
```

- [ ] **Step 4: Commit**

```bash
git add -A
git commit -m "chore: remove obsolete files (commands/, codex/, root SKILL.md, merged verifiers/helpers)"
```

---

## Task 20: Final Verification

- [ ] **Step 1: Verify all skill directories exist with SKILL.md**

```bash
for d in skills/*/; do
  skill_name=$(basename "$d")
  if [ -f "$d/SKILL.md" ]; then
    echo "OK: $skill_name"
  else
    echo "MISSING SKILL.md: $skill_name"
  fi
done
```

Expected: All 16 skills (using-dev-flow + dev-flow + 14 sub-skills) show OK.

- [ ] **Step 2: Verify all platform plugin files exist**

```bash
for f in .claude-plugin/plugin.json .codex-plugin/plugin.json .cursor-plugin/plugin.json gemini-extension.json GEMINI.md AGENTS.md CLAUDE.md .version-bump.json; do
  [ -f "$f" ] && echo "OK: $f" || echo "MISSING: $f"
done
```

Expected: All 8 files show OK.

- [ ] **Step 3: Verify version consistency across all plugin.json files**

```bash
grep -r '"version":' --include='*.json' . | grep -v node_modules | grep -v '.git'
```

Expected: All show "2.0.0".

- [ ] **Step 4: Verify no broken references 鈥?all skills reference existing phase files**

```bash
grep -r "phases/" skills/ | grep -oE "phases/[0-9a-z_-]+\.md" | sort -u | while read ref; do
  [ -f "$ref" ] && echo "OK: $ref" || echo "BROKEN: $ref"
done
```

Expected: All references resolve.

- [ ] **Step 5: Final commit if any fixes needed**

```bash
git add -A
git diff --cached --quiet || git commit -m "fix: address verification issues from Task 20"
```
