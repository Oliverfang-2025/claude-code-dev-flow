---
name: dev-flow-plugin-contribution
version: "2.3.0"
description: "Use when improving the dev-flow plugin itself and preparing a contribution branch or merge request for an upstream repository. Covers separating project-local adaptations from generic plugin changes, finding the real plugin git clone, avoiding cache/user secrets, validating Claude/Codex plugin metadata, and preparing commit/MR evidence."
---

# Dev-Flow Plugin Contribution

Use this skill to turn a local dev-flow improvement into a clean upstream contribution.

## First Boundary Check

Classify every proposed change before editing:

| Class | Include in upstream branch | Examples |
| --- | --- | --- |
| Generic plugin capability | Yes | Codex marketplace manifest, doctor compatibility, reusable workflow skill |
| Project adapter/config | No | `.dev-flow/config.md`, project-specific roles, database names, local build commands |
| Local machine state | Never | plugin cache, absolute user paths, `.env`, tokens, generated reports |

If a change mixes generic and project-specific content, extract only the generic method and move project facts into configurable placeholders.

## Contribution Workflow

1. Locate the real git clone.
   - Prefer a repository with `origin` pointing to the upstream dev-flow URL.
   - Do not edit installed plugin cache directories unless they are also git clones.
   - Confirm with `git status --short --branch` and `git remote -v`.

2. Create a contribution branch from current upstream main.
   - Fetch and fast-forward main first.
   - Use a descriptive branch, for example `codex/<short-purpose>`.
   - Never commit directly on `main`.

3. Keep the patch reviewable.
   - Group related changes: plugin metadata, scripts, skills, docs.
   - Do not bump version unless the maintainer asks.
   - Do not add repo-local generated outputs.

4. Scan for accidental local leakage.
   - Search for local absolute paths such as Windows user-profile paths and Unix home paths.
   - Search for secrets and env files: `token`, `password`, `.env`, `.pgpass`.
   - Search for project-only names introduced by the patch.

5. Validate before commit.
   - Run the relevant doctor script.
   - Validate JSON manifests with a JSON parser.
   - If Codex marketplace metadata changed, smoke-test local marketplace listing/install when feasible.
   - If skills changed, check every `SKILL.md` has valid YAML frontmatter with `name` and `description`.

6. Prepare the MR summary.
   - State the user problem.
   - List changed files by category.
   - Include verification commands and results.
   - Call out intentionally excluded project-local changes.

## MR Summary Template

```markdown
## What changed
- ...

## Why
- ...

## Verification
- [ ] `scripts/doctor.ps1`
- [ ] JSON manifest parse
- [ ] Codex marketplace smoke test

## Not included
- Project-local `.dev-flow/config.md`
- Local plugin cache or user paths
```

## Stop Conditions

Stop and ask the user before proceeding if:

- The upstream worktree has unrelated uncommitted changes.
- The change would require publishing a release tag or version bump.
- Validation requires credentials or private marketplace access the user has not approved.
- The only available implementation would copy project-specific rules into dev-flow core.
