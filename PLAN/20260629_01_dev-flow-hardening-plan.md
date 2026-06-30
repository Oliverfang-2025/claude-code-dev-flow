# Dev-Flow Expert Review Hardening Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the expert-review task: complete all P0 fixes and at least 60% of P1 fixes for dev-flow itself.

**Architecture:** Add a cross-platform Python state/doctor layer as the foundation, then route legacy shell/PowerShell wrappers through it. Keep enterprise capabilities optional and pattern-based so generic projects remain zero-intrusion.

**Tech Stack:** Python 3.8+ standard library, POSIX shell wrappers, PowerShell wrappers, Markdown skills/patterns/verifiers, GitHub Actions YAML.

---

## File Structure

- Create: `scripts/dev_flow_state.py` - UTF-8 safe state/learnings read-write, atomic replacement, backup rotation, lock sidecars, checkpoint/resume helpers, CLI entrypoints.
- Create: `scripts/dev_flow_doctor.py` - UTF-8 safe config frontmatter parser, schema validation, environment overlay merge, placeholder failure checks, CLI report.
- Create: `tests/test_dev_flow_state.py` - RED/GREEN coverage for state update, lock contention, backup rotation, worktree links, checkpoint/resume, learning redaction/archive.
- Create: `tests/test_dev_flow_doctor.py` - RED/GREEN coverage for nested config parsing, placeholder failure, minimal vs full config, environment overlays.
- Modify: `scripts/dev-flow-set-phase.ps1` - thin wrapper that delegates state mutation to `dev_flow_state.py`.
- Modify: `scripts/doctor.sh` and `scripts/doctor.ps1` - thin wrappers that delegate schema validation to `dev_flow_doctor.py`.
- Modify: `hooks/pre-commit` - block staged incomplete flow-state unless `DEVFLOW_BYPASS=1`, and log bypass evidence.
- Modify: `phases/_common.md`, `state/flow-state.md`, `phases/01-design.md`, `phases/05-worktree.md`, `phases/09-merge-verify.md`, `skills/dev-flow-worktree/SKILL.md`, `references/auto-mode.md`, `references/learning-pipeline.md`, `phases/12-submit-learnings.md`, `phases/10-commit.md` - document the Python state layer, anchors, checkpoint/resume, pre-commit behavior, and learnings pipeline.
- Modify: `.dev-flow.config.example.md` - add minimal/full schema markers, `environments`, security command hooks, and migration metadata.
- Create/modify: `patterns/backend/*.md`, `patterns/db/*.md`, `references/cicd.md`, `references/security.md`, `references/observability.md`, `verifiers/security-gate.md`, `verifiers/unit-coverage.md`, `.github/workflows/dev-flow-gates.yml`.
- Modify: version entrypoints from `.version-bump.json` - align all versions to `2.2.0`.

---

## Task 1: RED Tests For Python State Layer (FIX-P0-00/01/02/03/06)

- [x] Create `tests/test_dev_flow_state.py` with failing tests for UTF-8 Chinese preservation, atomic state update, required evidence, skip-risk evidence, backup creation, lock contention, stale lock takeover, `.dev-flow-session.link` resolution, checkpoint writing, RESUME generation, learning redaction, and archive rotation.
- [x] Run `py -3 -m unittest tests.test_dev_flow_state -v`.
- [x] Expected RED: import of `scripts.dev_flow_state` fails because the module does not exist.

## Task 2: GREEN State Layer (FIX-P0-00/01/02/03/06)

- [x] Implement `scripts/dev_flow_state.py` with standard-library-only functions and CLI subcommands: `set-phase`, `checkpoint`, `resume`, `append-learning`, `doctor-state`.
- [x] Use `encoding='utf-8', newline='\n'`, `tempfile.mkstemp`, `os.replace`, and backup rotation under `PLAN/.flow-state.bak/`.
- [x] Use sidecar lock JSON `{state}.lock` with pid/session_id/heartbeat and stale lock takeover after 30 minutes.
- [x] Resolve `.dev-flow-session.link` before falling back to `PLAN/*-flow-state.md`.
- [x] Redact secrets before writing learnings and archive when the active file exceeds the configured threshold.
- [x] Run `py -3 -m unittest tests.test_dev_flow_state -v`.
- [x] Expected GREEN: all state tests pass.

## Task 3: RED Tests For Doctor Schema (FIX-P0-00/04/P1-03)

- [x] Create `tests/test_dev_flow_doctor.py` with failing tests for nested YAML-like frontmatter parsing, missing required fields, unchanged placeholders as FAIL, OSAT residue as FAIL, minimal quick config, full config optional warnings, environment overlay merge via `DEVFLOW_ENV`, port/path/command validation behavior.
- [x] Run `py -3 -m unittest tests.test_dev_flow_doctor -v`.
- [x] Expected RED: import of `scripts.dev_flow_doctor` fails because the module does not exist.

## Task 4: GREEN Doctor Layer (FIX-P0-00/04/P1-03)

- [x] Implement `scripts/dev_flow_doctor.py` with a small indentation-based parser for config frontmatter and no PyYAML dependency.
- [x] Provide `load_config`, `merge_environment`, `validate_config`, and CLI output that exits non-zero on hard failures.
- [x] Update `doctor.sh` and `doctor.ps1` to locate Python and delegate to `scripts/dev_flow_doctor.py`.
- [x] Run `py -3 -m unittest tests.test_dev_flow_doctor -v`.
- [x] Expected GREEN: all doctor tests pass.

## Task 5: Script/Phase Integration (FIX-P0-00..04)

- [x] Modify `scripts/dev-flow-set-phase.ps1` to call `dev_flow_state.py set-phase` instead of reading/writing Markdown itself.
- [x] Update `_common.md §update-flow-state`, `state/flow-state.md`, `01-design.md`, `05-worktree.md`, `09-merge-verify.md`, and worktree skill docs for Python state writes, absolute anchors, bidirectional links, in_progress semantics, checkpoint/resume flow, and stale lock recovery.
- [x] Run the state tests plus a manual CLI update on a temporary copied flow-state.
- [x] Expected GREEN: Chinese evidence survives and the copied state updates exactly one phase row.

## Task 6: Pre-Commit Enforcement (FIX-P0-05)

- [x] Add failing shell-level probe using a temp repo or staged fixture to show incomplete `flow-state.md` currently does not block commit.
- [x] Modify `hooks/pre-commit` so incomplete staged flow-state files fail unless `DEVFLOW_BYPASS=1`.
- [x] Record bypass evidence in `.dev-flow-bypass.log` and block that log from accidental omission only if bypass was used.
- [x] Run the probe twice: without bypass (fail) and with bypass (pass + audit log).

## Task 7: P1 Enterprise Capability Set (FIX-P1-01/03/04/05)

- [x] Downshift generic parts of semicon messaging, transaction, online migration, soft delete, and audit guidance into `patterns/backend/` and `patterns/db/`.
- [x] Leave semicon files as industry-specific overlays that reference the generic patterns instead of duplicating them.
- [x] Add `references/cicd.md`, `.github/workflows/dev-flow-gates.yml`, `references/security.md`, `verifiers/security-gate.md`, and config hooks for optional CI/security integration.
- [x] Update relevant templates/verifiers so generic projects can opt in without semicon patterns.
- [x] Verify `patterns/backend/` contains more than one generic backend pattern and no new duplicated semicon-only examples.

## Task 8: Version Alignment (FIX-P1-02)

- [x] Remove BOM from `.version-bump.json` if present.
- [x] Align `gemini-extension.json`, all skill frontmatter versions, README version history, and CHANGELOG entries with `2.2.0`.
- [x] Add a version audit test or script assertion that checks every `.version-bump.json` target.
- [x] Run the version audit and full Python tests.

## Task 9: Final Review And Gates

- [x] Run `py -3 -m unittest discover -s tests -v`.
- [x] Run U+FFFD scan over all tracked text files.
- [x] Run `git diff --check`.
- [x] Review `git diff` against FIX-P0/P1 scope and update this flow-state with evidence.
- [x] Commit atomic changes with messages carrying FIX IDs.
