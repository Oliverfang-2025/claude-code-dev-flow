---
name: using-dev-flow
description: "Use when starting any conversation involving development tasks. Establishes how to find and use dev-flow skills, requiring Skill tool invocation before ANY response. Triggers: '/dev-flow', 'dev-flow', '浠庤璁″紑濮?, '瀹屾暣娴佺▼', '鏂板姛鑳?, '鏂版ā鍧?, '淇?bug', 'code review', '璺戞祴璇?, '鎻愪氦浠ｇ爜'. Skip for: single-line fixes, doc-only changes, exploration questions with no intent to implement."
version: "2.1.1"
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

1. **User's explicit instructions** (CLAUDE.md, GEMINI.md, AGENTS.md, direct requests) 鈥?highest priority
2. **Dev-flow skills** 鈥?override default system behavior where they conflict
3. **Default system prompt** 鈥?lowest priority

## Platform Detection

At session start, load the appropriate platform tools reference:

| Platform | Detection | Load |
|----------|-----------|------|
| Claude Code | `Skill` tool available | 鈥?(native) |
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
| New feature / large change / "浠庤璁″紑濮? | `dev-flow:full` | Process |
| Standard feature (4-15 files) | `dev-flow:standard` | Process |
| Quick fix (1-3 files) / "淇?bug" | `dev-flow:quick` | Process |
| Design / requirements | `dev-flow:design` | Process |
| Plan / "鍋氳鍒? | `dev-flow:plan` | Process |
| Implement code | `dev-flow:implement` | Implementation |
| Code review | `dev-flow:code-review` | Implementation |
| E2E testing | `dev-flow:e2e` | Implementation |
| Commit | `dev-flow:commit` | Implementation |
| Unknown / progress check | `dev-flow` (router) | Router |

## Three-Tier Preset Routing

| Preset | Files | Skills Executed | Gate 涓ユ牸搴?|
|--------|-------|-----------------|------------|
| **quick** (S) | 1-3 files, known pattern | design 鈫?plan 鈫?worktree 鈫?implement 鈫?code-review 鈫?commit | 杞婚噺锛? 瑙嗚 review锛岃烦杩?E2E/verify/merge-verify |
| **standard** (M) | 4-15 files, 1-2 modules | design 鈫?review 鈫?test-doc 鈫?plan 鈫?worktree 鈫?implement 鈫?code-review 鈫?e2e 鈫?verify 鈫?merge-verify 鈫?commit | 鏍囧噯锛? 杞?review锛孭0+P1 闂ㄧ锛寁erify 鍙€?|
| **full** (L) | 16+ files, 3+ modules | design 鈫?review 鈫?test-doc 鈫?plan 鈫?worktree 鈫?implement 鈫?code-review 鈫?e2e 鈫?verify 鈫?merge-verify 鈫?commit | 鏈€涓ワ細2 杞?review锛孭0+P1+P2 闂ㄧ锛寁erify 蹇呴€?|

**full 棰勮 Iron Law锛?*
- Phase 01 (design) 鏄敮涓€浜や簰闃舵锛氭墍鏈夐渶姹傞棶棰樺湪姝ら€愪竴纭
- design 鏂囨。纭鍚庤繘鍏ユ棤浜哄€煎畧妯″紡锛歅hase 02~10 鑷姩鎸夊簭鎵ц锛屼笉鏆傚仠绛夊緟鐢ㄦ埛
- 涓嶅緱璺宠繃浠讳綍闃舵锛氳烦杩?= 杩濆弽 Iron Law
- Gate 涓ユ牸搴︽彁鍗囷細review 2 杞氦鍙夐獙璇併€乧ode-review Critical 淇鍚庢娊鏌ャ€丒2E P2 鈮?80%銆乵erge-verify 2 杞€乿erify 蹇呴€?
**How to choose:** When in doubt, use standard. First-time users should use standard or full. If quick scope exceeds 3 files, escalate to standard.
## Red Flags

| Thought | Reality |
|---------|---------|
| "This is just a quick fix" | Check scope. If 1-3 files 鈫?quick. If more 鈫?standard. |
| "I'll just start coding" | Use dev-flow:quick at minimum (design 鈫?plan 鈫?worktree 鈫?implement 鈫?review 鈫?commit). |
| "This doesn't need dev-flow" | If it involves code changes, dev-flow applies. |
| "I can skip code review" | Only for trivial docs changes. All code changes get reviewed. |
| "I remember this skill" | Skills evolve. Invoke the current version. |

## Skill Types

**Rigid** (dev-flow phases): Follow exactly. Each phase has pre-conditions, gates, and flow-state tracking.

**Flexible** (dev-flow router): The router adapts to scope and can be re-entered mid-flow.

## User Instructions

Instructions say WHAT, not HOW. "Add X" or "Fix Y" doesn't mean skip the workflow 鈥?it means use the appropriate preset.
