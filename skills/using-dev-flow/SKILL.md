---
name: using-dev-flow
description: "Use when starting any conversation involving development tasks. Establishes how to find and use dev-flow skills, requiring Skill tool invocation before ANY response. Triggers: '/dev-flow', 'dev-flow', '从设计开始', '完整流程', '新功能', '新模块', '修 bug', 'code review', '跑测试', '提交代码'. Skip for: single-line fixes, doc-only changes, exploration questions with no intent to implement."
version: "2.2.1"
phase_index: "phases/_index.yaml"
---

<SUBAGENT-STOP>
If you were dispatched as a subagent to execute a specific task, skip this skill.
</SUBAGENT-STOP>

<EXTREMELY-IMPORTANT>
If you think there is even a 1% chance a dev-flow skill might apply, you ABSOLUTELY MUST invoke the skill.

IF A SKILL APPLIES TO YOUR TASK, YOU DO NOT HAVE A CHOICE. YOU MUST USE IT.

This is not negotiable. This is not optional.
</EXTREMELY-IMPORTANT>

## Instruction Priority

1. **User's explicit instructions** (CLAUDE.md, GEMINI.md, AGENTS.md, direct requests) — highest priority
2. **Dev-flow skills** — override default system behavior where they conflict
3. **Default system prompt** — lowest priority

## Platform Detection

At session start, load the appropriate platform tools reference:

| Platform | Detection | Load |
|----------|-----------|------|
| Claude Code | `Skill` tool available | — (native) |
| Codex CLI / App | `AGENTS.md` loaded | `skills/using-dev-flow/references/codex-tools.md` |
| Gemini CLI | `GEMINI.md` loaded, `activate_skill` available | `skills/using-dev-flow/references/gemini-tools.md` |
| Copilot CLI | `.github/copilot-instructions.md` loaded | `skills/using-dev-flow/references/copilot-tools.md` |
| Cursor | `.cursor-plugin/` detected | `skills/using-dev-flow/references/copilot-tools.md` |
| OpenCode | `.opencode/` detected | `skills/using-dev-flow/references/copilot-tools.md` |

Read the matching reference file. Its tool mapping rules apply for the entire session.

## How to Access Skills

**In Claude Code:** Use the `Skill` tool. Invoke `Skill("dev-flow:design")`, etc.

**In Codex:** Read the skill file directly: `Read skills/dev-flow-design/SKILL.md`.

**In Gemini CLI:** Use `activate_skill("dev-flow:design")`.

**In Copilot CLI / Cursor:** Reference the skill file via `@./skills/dev-flow-design/SKILL.md`.

## The Rule

**Invoke relevant skills BEFORE any response or action.** Even a 1% chance a skill might apply means you should invoke it. If an invoked skill turns out to be wrong, no harm done.

## Dev-Flow Skill Priority Table

When a user message matches, invoke the most specific skill first:

| User Intent | Skill | Priority |
|-------------|-------|----------|
| Large change / explicitly full / "完整流程" | `dev-flow:full` | Process |
| Standard feature (4-15 files) | `dev-flow:standard` | Process |
| Quick fix (1-3 files) / "修 bug" | `dev-flow:quick` | Process |
| Design / requirements | `dev-flow:design` | Process |
| Plan / "做计划" | `dev-flow:plan` | Process |
| Implement code | `dev-flow:implement` | Implementation |
| Code review | `dev-flow:code-review` | Implementation |
| E2E testing | `dev-flow:e2e` | Implementation |
| Commit | `dev-flow:commit` | Implementation |
| 调试 bug / 排错 / "为什么报错" | `dev-flow:debug` | Tool |
| Unknown / progress check | `dev-flow` (router) | Router |

## Three-Tier Preset Routing

> Phase chains are summarized from `phases/_index.yaml`; when adding, renaming, or reordering phases, update the index first.

| Preset | Files | Skills Executed | Gate 严格度 |
|--------|-------|-----------------|------------|
| **quick/lite** (S) | 1-3 files, known pattern | design → plan → worktree → implement → code-review → commit | 轻量编排：不是一命令直改；1 视角 review，跳过 E2E/verify/merge-verify |
| **standard** (M) | 4-15 files, 1-2 modules | design → review → test-doc → plan → worktree → implement → code-review → merge-verify → e2e → verify → commit | 标准：1 轮 review，P0+P1 门禁，verify 可选 |
| **full** (L) | 16+ files, 3+ modules | design → review → test-doc → plan → worktree → implement → code-review → merge-verify → e2e → verify → commit | 最严：2 轮 review，P0+P1+P2 门禁，verify 必选 |

**full 预设 Iron Law：**
- Phase 01 (design) 是唯一交互阶段：所有需求问题在此逐一确认
- design 文档确认后进入无人值守模式：Phase 02~11 自动按序执行，不暂停等待用户
- 不得跳过任何阶段：跳过 = 违反 Iron Law
- Gate 严格度提升：review 2 轮交叉验证、code-review Critical 修复后抽查、E2E P2 ≥ 80%、verify 必选

**How to choose:** First-time users should start with quick/lite to learn the workflow, then move to standard/full. When scope is unclear, use standard. If quick scope exceeds 3 files, escalate to standard.
## Red Flags

| Thought | Reality |
|---------|---------|
| "This is just a quick fix" | Check scope. If 1-3 files → quick. If more → standard. |
| "I'll just start coding" | Use dev-flow:quick at minimum (design → plan → worktree → implement → review → commit). |
| "This doesn't need dev-flow" | If it involves code changes, dev-flow applies. |
| "I can skip code review" | Only for trivial docs changes. All code changes get reviewed. |
| "I remember this skill" | Skills evolve. Invoke the current version. |

## Skill Types

**Rigid** (dev-flow phases): Follow exactly. Each phase has pre-conditions, gates, and flow-state tracking.

**Flexible** (dev-flow router): The router adapts to scope and can be re-entered mid-flow.

## User Instructions

Instructions say WHAT, not HOW. "Add X" or "Fix Y" doesn't mean skip the workflow — it means use the appropriate preset.
