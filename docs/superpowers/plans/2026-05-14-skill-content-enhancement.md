# Skill Content Enhancement Implementation Plan

> **For agentic workers:** Execute tasks sequentially. Tasks 2-14 depend on Task 1 (_common.md). Tasks 2-14 are independent of each other and can be parallelized.

**Goal:** Upgrade 13 sub-skill SKILL.md files + _common.md from skeleton outlines (~750 lines total) to complete executable instruction documents (~3190 lines), integrating superpowers methodology (3207 lines source).

**Architecture:** Layered approach — _common.md as shared foundation (verification + debugging), each SKILL.md self-contained with Part I (methodology) + Part II (dev-flow execution via phases/ reference). Content is markdown documentation, not code.

**Tech Stack:** Markdown editing only. Source files in superpowers plugin cache at `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/`. Target files in dev-flow repo at `D:/02.development/claude-dev-flow/`.

---

## Source Reference Map

Each task reads from a specific superpowers source file and integrates into a specific target file. The source files are:

| Source ID | Path | Lines |
|-----------|------|-------|
| SRC-brainstorming | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/brainstorming/SKILL.md` | 164 |
| SRC-tdd | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/test-driven-development/SKILL.md` | 371 |
| SRC-subagent | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/subagent-driven-development/SKILL.md` | 279 |
| SRC-executing | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/executing-plans/SKILL.md` | 70 |
| SRC-dispatching | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/dispatching-parallel-agents/SKILL.md` | 182 |
| SRC-requesting | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/requesting-code-review/SKILL.md` | 103 |
| SRC-receiving | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/receiving-code-review/SKILL.md` | 213 |
| SRC-finishing | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/finishing-a-development-branch/SKILL.md` | 251 |
| SRC-worktrees | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/using-git-worktrees/SKILL.md` | 215 |
| SRC-writing-plans | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/writing-plans/SKILL.md` | 152 |
| SRC-verification | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/verification-before-completion/SKILL.md` | 139 |
| SRC-debugging | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/systematic-debugging/SKILL.md` | 296 |

---

### Task 1: Enhance _common.md shared layer

**Files:**
- Modify: `phases/_common.md` (142 → ~350 lines)

**Sources:** SRC-verification (139 lines), SRC-debugging (296 lines)

- [ ] **Step 1: Read current _common.md**

Read `phases/_common.md` to understand current structure (§load-learning, §capture-learning, §update-flow-state, §gate-verification, §required-reading-pattern, §error-handling-pattern, §platform-adaptation).

- [ ] **Step 2: Read source files**

Read SRC-verification and SRC-debugging in full.

- [ ] **Step 3: Enhance §gate-verification**

After the existing "通用验证清单" bullet list, add the following subsections (in Chinese, adapting from SRC-verification):

1. **Iron Law** paragraph: "没有运行验证命令就不能声称完成。违反此规则的字面意义即违反其精神。"
2. **Gate Function** 五步流程: IDENTIFY → RUN → READ → VERIFY → CLAIM
3. **常见声称 vs 必要证据** 对照表 (6 rows: Tests pass, Build succeeds, Bug fixed, Requirements met, Regression test works, Agent completed)
4. **Red Flags** 列表: 使用 "should/probably/seems to"、在验证前表达满意、commit/push 前未验证
5. **Rationalization Prevention** 对照表 (8 rows)

Remove "禁止跳过" and "每个 Gate 条件必须有明确的通过/不通过判定" — superseded by the detailed Iron Law and Gate Function.

- [ ] **Step 4: Enhance §error-handling-pattern**

Replace the current "### 系统化调试（自包含，v2.0）" 5-line outline with the full 4-phase process from SRC-debugging:

1. **Iron Law** paragraph: "没有找到根因就不能提修复。Symptom fixes are failure."
2. **四阶段流程**: Root Cause Investigation → Pattern Analysis → Hypothesis and Testing → Implementation
   - Phase 1: Read errors carefully, Reproduce consistently, Check recent changes, Gather evidence in multi-component systems, Trace data flow
   - Phase 2: Find working examples, Compare against references, Identify differences, Understand dependencies
   - Phase 3: Form single hypothesis, Test minimally, Verify before continuing, When you don't know — say so
   - Phase 4: Create failing test case, Implement single fix, Verify fix, If fix doesn't work (count attempts, 3+ → question architecture)
3. **3+ 失败规则**: 3 次修复失败 → STOP → 质疑架构 → 和用户讨论
4. **Common Rationalizations** 对照表 (8 rows)
5. **Quick Reference** 表 (4 phases x 3 columns)

Keep the existing "### 统一错误处理" table below — it's dev-flow specific.

- [ ] **Step 5: Verify _common.md structure**

Confirm all 7 sections are present: §load-learning, §capture-learning, §update-flow-state, §gate-verification (enhanced), §required-reading-pattern, §error-handling-pattern (enhanced), §platform-adaptation.

- [ ] **Step 6: Commit**

```bash
git add phases/_common.md
git commit -m "docs: enhance _common.md with full verification and debugging methodology"
```

---

### Task 2: Rewrite dev-flow:design SKILL.md

**Files:**
- Rewrite: `skills/dev-flow:design/SKILL.md` (~60 → ~280 lines)

**Sources:** SRC-brainstorming (164 lines)

- [ ] **Step 1: Read source and current file**

Read SRC-brainstorming in full. Read current `skills/dev-flow:design/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with:

```
# Design: 需求梳理与设计文档

> 合并自 superpowers:brainstorming v5.1.0 + dev-flow phase 01

## 前置检查

- flow-state 文件存在（本阶段创建新的）
- 无其他活跃 flow-state（或用户确认新建）

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## Part I: 需求探索（来自 superpowers:brainstorming）

### 核心原则

1. **禁止跳到实现** — 先充分探索用户意图、需求和设计
2. **"Too Simple" anti-pattern** — 每个项目都走完探索流程。设计可以很短（真正简单的项目几句话），但必须呈现并获得批准
3. **不假设** — 不确定就问
4. **不过度设计** — 解决当前问题，不预测未来
5. **1% 原则** — 有不确定的地方就确认

### 流程

#### 1. 探索项目上下文
检查文件、文档、最近提交。

#### 2. 评估范围
如果请求描述了多个独立子系统（如 "一个包含聊天、文件存储、计费和分析的平台"），立即标记。不要花时间细化一个需要先分解的项目。帮助用户分解为子项目：独立的部分是什么、它们如何关联、应该按什么顺序构建？然后对第一个子项目走正常设计流程。

#### 3. 逐一提问
- 每次 **1 个问题**（不要一次问多个）
- 优先多选题，开放式也行
- 一个话题需要深入就拆成多个问题
- 聚焦理解：目的、约束、成功标准
- 功能边界（做什么 / 不做什么）
- 用户角色和使用场景
- 与现有系统的交互点
- 非功能性需求（性能、安全、可维护性）

#### 4. 提出 2-3 个方案
- 附权衡分析（复杂度、风险、时间）
- 先呈现推荐方案并说明理由
- 用户确认后再进入文档编写

#### 5. 分段呈现设计
- 按复杂度缩放每段：简单的几句话，复杂的 200-300 字
- 每段呈现后问"到目前为止这样对吗？"
- 覆盖：架构、组件、数据流、错误处理、测试
- 随时准备回退和澄清

#### 6. 设计隔离性
将系统分解为更小的单元，每个有：
- 一个明确目的
- 通过明确定义的接口通信
- 可独立理解和测试

对每个单元，能回答：它做什么？怎么用？依赖什么？
能在不读内部实现的情况下理解它吗？能改内部而不破坏消费者吗？
如果不能，边界需要调整。

#### 7. 现有代码库
- 先探索当前结构，遵循已有模式
- 现有代码有影响当前工作的问题（如文件太大、边界不清）→ 作为设计的一部分包含针对性改进
- 不提议无关重构，聚焦当前目标

#### 8. Spec 自审
写完设计文档后，用新视角检查：

1. **Placeholder 扫描**: 有 "TBD"、"TODO"、未完成章节、模糊需求？修复。
2. **内部一致性**: 有章节相互矛盾吗？架构和功能描述一致吗？
3. **范围检查**: 够聚焦到单个实施计划吗？还是需要分解？
4. **歧义检查**: 有需求能被两种方式理解吗？如果是，选一个并明确。

发现问题 → 内联修复。不需要重新自审 — 修完继续。

#### 9. 用户审阅
Spec 自审通过后，请用户审阅：

> "设计文档已写入 `{path}`。请在开始编写实施计划前审阅，如有需要修改的地方请告诉我。"

等待用户回复。如果要求修改，修改后重新运行自审。用户批准后才继续。

### HARD-GATE

在设计获得用户批准之前，不得调用任何实施 skill、写代码、创建项目或采取任何实施行动。

## Part II: 设计文档产出（dev-flow 增量）

### 执行步骤

Read `phases/01-design.md`，按指令执行：

1. **Initialize Flow State** — 创建 `{{config.paths.plan_dir}}YYYYMMDD_NN_xxx-flow-state.md`
2. **Load Design Template** — Read `prompts/design-template.md`
3. **Write Design Document** — 按 13 章结构产出设计文档
4. **Gate Verification** — 13 章完整性 + 场景完整性 + 数据样本 + 线框图
5. **Update Flow State** — Phase 01 → completed
6. **Capture Learning** — 记录设计阶段经验

### 防幻觉协议

- Backend: Read 实际文件确认类签名、import 路径
- Database: 查询实际 DB schema 确认字段名
- Frontend: Read 实际文件确认组件名、API 调用
- 禁止凭记忆写代码引用

### 使用模板

- `prompts/design-template.md` — 13 章设计文档骨架

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 建议下一步（preset 感知）：
- quick preset → `/dev-flow:plan`
- standard/full preset → `/dev-flow:review`
- 无 preset → `/dev-flow:review`
```

- [ ] **Step 3: Verify file structure**

Confirm: frontmatter → title → 前置检查 → 项目配置 → Part I (需求探索, 9 步 checklist, HARD-GATE) → Part II (执行步骤, 防幻觉, 模板, 完成动作).

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow:design/SKILL.md"
git commit -m "docs: rewrite dev-flow:design with full brainstorming methodology"
```

---

### Task 3: Rewrite dev-flow:implement SKILL.md

**Files:**
- Rewrite: `skills/dev-flow:implement/SKILL.md` (~70 → ~400 lines)

**Sources:** SRC-tdd (371 lines), SRC-subagent (279 lines), SRC-executing (70 lines)

- [ ] **Step 1: Read sources and current file**

Read SRC-tdd, SRC-subagent, SRC-executing in full. Read current `skills/dev-flow:implement/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 5 Parts:

**Part I: 执行模式选择** — 两种模式（Subagent vs 内联），判定流程图（Have plan? → Tasks independent? → Subagent support? → 选模式）。

**Part II: TDD 规范（来自 test-driven-development）** — Full content including:
- Iron Law: "NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST"
- Red-Green-Refactor 循环 with flow diagram (RED → Verify RED → GREEN → Verify GREEN → REFACTOR → repeat)
- Each phase with requirements (RED: one behavior, clear name, real code; Verify RED: mandatory, confirm fail not error; GREEN: simplest code, Good/Bad examples; Verify GREEN: mandatory, all tests pass; REFACTOR: clean up only)
- 测试质量标准表 (Minimal / Clear / Shows intent)
- "Why Order Matters" section (5 anti-patterns with explanations)
- Common Rationalizations 表 (11 rows, each with Excuse → Reality)
- Red Flags 列表 (13 items — "Code before test", "Test passes immediately", etc.)
- When Stuck 表 (4 rows: Don't know how to test, Test too complicated, Must mock everything, Test setup huge)
- Verification Checklist (8 items)

**Part III: Subagent 执行模式（来自 subagent-driven-development）** — Full content including:
- 核心原则: 新 subagent per task, 两阶段 review, 连续执行
- Per-task execution loop (implementer → spec reviewer → code quality reviewer)
- Subagent 状态处理表 (DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT, BLOCKED with specific actions)
- 模型选择策略 (mechanical → fast, integration → standard, architecture → most capable)
- Red Flags (10 items: never start on main, never skip reviews, never parallel implementers, never let subagent read plan file, etc.)

**Part IV: 内联执行模式（来自 executing-plans）** — Flow: load plan → review critically → execute tasks → stop when blocked. When to stop (5 situations).

**Part V: Dev-Flow 模块验证** — Keep existing content from current SKILL.md Part III (Read phases/06-implement.md, environment self-check, task execution order, three-layer verification, quality gate, graph tool fallback, platform adaptation, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm all 5 Parts present. Part II should have Iron Law, full cycle, tables, examples. Part III should have execution loop, status table, model selection, red flags.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow:implement/SKILL.md"
git commit -m "docs: rewrite dev-flow:implement with full TDD + subagent + executing methodology"
```

---

### Task 4: Rewrite dev-flow:code-review SKILL.md

**Files:**
- Rewrite: `skills/dev-flow:code-review/SKILL.md` (~65 → ~350 lines)

**Sources:** SRC-requesting (103 lines), SRC-receiving (213 lines), SRC-dispatching (182 lines, partial)

- [ ] **Step 1: Read sources and current file**

Read SRC-requesting, SRC-receiving, SRC-dispatching in full. Read current `skills/dev-flow:code-review/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 4 Parts:

**Part I: 审查发起（来自 requesting-code-review）** — When to request review (mandatory + optional), How to request (3 steps: get SHAs, dispatch reviewer, act on feedback by severity), Integration with workflows.

**Part II: 接收审查反馈（来自 receiving-code-review）** — Full content including:
- 核心原则: 验证后再实施，技术正确性高于社交舒适
- 六步响应模式: READ → UNDERSTAND → VERIFY → EVALUATE → RESPOND → IMPLEMENT
- 禁止的响应 (3 examples of forbidden responses + what to do instead)
- 处理不清晰反馈 (stop all implementation, clarify everything first, with example)
- 来源区分处理 (from user: trust but ask unclear scope; from external: verify 5 items before implementing)
- YAGNI 检查 (grep codebase for actual usage before implementing "proper" solution)
- 实施顺序 (clarify → blocking → simple → complex, test each)
- 何时 Push Back (6 situations with how to push back)
- 正确承认反馈 (3 good examples, 4 forbidden examples, why no thanks)
- 推翻自己的 Push Back (2 good examples, 2 bad examples)

**Part III: 并行专家调度** — Brief version referencing dev-flow:review for full details. Only keep the preset-to-experts mapping table (quick: 1, standard: 2-3, full: 4) and agent prompt structure guidelines.

**Part IV: Dev-Flow 代码审查执行** — Keep existing content (Read phases/07-code-review.md, 8-step process, templates, platform adaptation, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm Part II has all receiving-code-review elements: 6-step pattern, forbidden responses, unclear feedback, source handling, YAGNI, implementation order, push back, acknowledgment.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow:code-review/SKILL.md"
git commit -m "docs: rewrite dev-flow:code-review with full requesting + receiving + dispatching methodology"
```

---

### Task 5: Rewrite dev-flow:review SKILL.md

**Files:**
- Rewrite: `skills/dev-flow:review/SKILL.md` (~50 → ~250 lines)

**Sources:** SRC-dispatching (182 lines), SRC-requesting (103 lines)

- [ ] **Step 1: Read sources and current file**

Read SRC-dispatching and SRC-requesting. Read current `skills/dev-flow:review/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 3 Parts:

**Part I: 并行专家调度（来自 dispatching-parallel-agents）** — Full content including:
- 核心原则 (one agent per independent problem domain, concurrent work)
- 何时使用 / 不使用 decision flow
- 调度模式 (4 steps: identify domains, create focused prompts, dispatch in parallel, review and integrate)
- Agent Prompt 质量标准表 (good vs bad prompts, 4 dimensions)
- Real Example (6 failures across 3 files, 3 agents dispatched in parallel, results)
- Key Benefits (4 items)
- When NOT to use (4 situations)

**Part II: 审查发起（来自 requesting-code-review）** — Review timing, initiation principles, how to dispatch design reviewers specifically.

**Part III: Dev-Flow 设计评审执行** — Keep existing content (Read phases/02-review.md, preset-aware expert selection, review templates, critical auto-fix loop, flow-state update, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm Part I has full dispatching methodology. Part III has preset-aware expert mapping.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow:review/SKILL.md"
git commit -m "docs: rewrite dev-flow:review with full parallel agent dispatch + review methodology"
```

---

### Task 6: Rewrite dev-flow:plan SKILL.md

**Files:**
- Rewrite: `skills/dev-flow:plan/SKILL.md` (~55 → ~220 lines)

**Sources:** SRC-writing-plans (152 lines)

- [ ] **Step 1: Read source and current file**

Read SRC-writing-plans. Read current `skills/dev-flow:plan/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: 计划编写规范（来自 writing-plans）** — Full content including:
- 核心假设 (skilled developer, zero codebase context, weak test design knowledge)
- 范围检查 (multiple subsystems → split plans)
- 文件结构映射 (before tasks, map all files and responsibilities, design units with clear boundaries)
- Task 粒度 (each step = one action, 2-5 minutes, with examples)
- 计划文档头部 (Goal / Architecture / Tech Stack template)
- Task 结构模板 (Files + Steps with checkboxes and code blocks + Commit)
- 禁止的占位符 (7 items with specific patterns)
- 自审清单 (3 steps: spec coverage, placeholder scan, type consistency)

**Part II: Dev-Flow 防幻觉核实** — Keep existing content (Read phases/04-plan.md, anti-hallucination verification, gate, flow-state, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm Part I has all 7 forbidden placeholder patterns and 3-step self-review checklist.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow:plan/SKILL.md"
git commit -m "docs: rewrite dev-flow:plan with full writing-plans methodology"
```

---

### Task 7: Rewrite dev-flow:worktree SKILL.md

**Files:**
- Rewrite: `skills/dev-flow:worktree/SKILL.md` (~60 → ~250 lines)

**Sources:** SRC-worktrees (215 lines)

- [ ] **Step 1: Read source and current file**

Read SRC-worktrees. Read current `skills/dev-flow:worktree/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: Worktree 管理（来自 using-git-worktrees）** — Full content including:
- 核心原则 (detect existing → native tools → git fallback, never fight the harness)
- Step 0: 检测已有隔离 (GIT_DIR != GIT_COMMON check, submodule guard, report branch state, ask consent)
- Step 1a: 原生工具优先 (Claude Code: EnterWorktree, other platforms' native tools)
- Step 1b: Git Worktree Fallback — 目录选择优先级 (4 levels: user preference → existing local → existing global → default .worktrees/), 安全验证 (git check-ignore, add to .gitignore if needed), 创建命令, 沙箱 fallback
- Step 3: 项目设置 (auto-detect: Node.js/Rust/Python/Go + dev-flow config)
- Step 4: 验证干净基线 (run tests, report ready)
- Quick Reference 表 (11 scenarios)
- 常见错误 (4 items: fighting harness, skipping detection, skipping ignore verification, assuming directory)
- Red Flags (never/always lists)

**Part II: Dev-Flow 环境初始化** — Keep existing content (Read phases/05-worktree.md, 6-step process, platform adaptation, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm Step 0 has submodule guard. Step 1b has directory priority (4 levels) and git check-ignore safety.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow:worktree/SKILL.md"
git commit -m "docs: rewrite dev-flow:worktree with full git worktrees methodology"
```

---

### Task 8: Rewrite dev-flow:merge-verify SKILL.md

**Files:**
- Rewrite: `skills/dev-flow:merge-verify/SKILL.md` (~55 → ~280 lines)

**Sources:** SRC-finishing (251 lines)

- [ ] **Step 1: Read source and current file**

Read SRC-finishing. Read current `skills/dev-flow:merge-verify/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: 完成开发分支（来自 finishing-a-development-branch）** — Full content including:
- Step 1: 验证测试 (must pass before presenting options, stop if fail)
- Step 2: 检测环境 (GIT_DIR vs GIT_COMMON, 3 states → different menus)
- Step 3: 确定基准分支
- Step 4: 呈现选项 — 标准 4 选项 (merge locally / push+PR / keep / discard) + 精简 3 选项 (detached HEAD). No explanation, concise options.
- Step 5: 执行选择 — 详细 4 种选项的执行步骤:
  - Option 1: cd main root → checkout → pull → merge → verify tests → cleanup → delete branch
  - Option 2: push → create PR (title + summary + test plan) → **不清理 worktree**
  - Option 3: report → 不清理
  - Option 4: **confirm "discard"** → list what's deleted → cleanup → force delete
- Step 6: 清理工作区 — Only Options 1 & 4. Provenance check (.worktrees/ paths → we clean; other paths → don't touch). cd main root before worktree remove. Never remove from inside worktree. Run git worktree prune.
- Quick Reference 表 (4 options x 4 dimensions)
- 常见错误 (5 items: skip tests, open-ended questions, cleanup worktree for PR, delete branch before worktree, remove from inside worktree)
- Red Flags (never/always lists)

**Part II: Dev-Flow 合并验证执行** — Keep existing content (Read phases/09-merge-verify.md, 6-step process where merge and cleanup use Part I's full flow, platform adaptation, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm 4-option menu with exact wording. Provenance check logic. Cleanup only for Options 1 & 4.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow:merge-verify/SKILL.md"
git commit -m "docs: rewrite dev-flow:merge-verify with full finishing-a-development-branch methodology"
```

---

### Task 9: Rewrite dev-flow:verify SKILL.md

**Files:**
- Rewrite: `skills/dev-flow:verify/SKILL.md` (~50 → ~180 lines)

**Sources:** SRC-verification (139 lines, partial — instance for business verification)

- [ ] **Step 1: Read source and current file**

Read SRC-verification. Read current `skills/dev-flow:verify/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: 业务验证原则（来自 verification-before-completion，业务验证实例化版本）** — Including:
- Iron Law: "没有运行验证命令就不能声称完成"
- 业务验证的 Gate Function: IDENTIFY → RUN → READ → VERIFY → CLAIM (adapted for business operations: start services, operate UI, check data)
- 业务验证特有的声称 vs 证据对照表 (4 rows: 审计路径通、用户动线不断裂、前后端对齐、数据闭环 — each with "必须有" and "不够" columns)
- Rationalization Prevention 表 (3 rows specific to business verification)

**Part II: Dev-Flow 业务验证执行** — Keep existing content (Read phases/08b-verify.md, execution steps, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm business-specific claims table has 4 rows with concrete evidence requirements.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow:verify/SKILL.md"
git commit -m "docs: rewrite dev-flow:verify with business verification methodology"
```

---

### Task 10: Rewrite dev-flow:e2e SKILL.md

**Files:**
- Rewrite: `skills/dev-flow:e2e/SKILL.md` (~55 → ~200 lines)

**Sources:** No direct superpowers source. E2E methodology from dev-flow's own experience + helpers/e2e-playwright-patterns.md.

- [ ] **Step 1: Read current file and references**

Read current `skills/dev-flow:e2e/SKILL.md`. Read `helpers/e2e-playwright-patterns.md` for pattern reference. Read `phases/08-e2e.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: E2E 测试方法论** — Including:
- 测试优先级 (P0/P1/P2 with definitions: P0 core business, P1 important auxiliary, P2 edge cases)
- E2E 编写原则 (5 items: test user behavior not implementation, independent cases, idempotent data, real browser operations, condition-based waiting)
- 10 个 Playwright 模式摘要 (reference helpers/e2e-playwright-patterns.md: toast racing, date serialization, real click, session reuse, form filling, wait for network idle, dropdown select, file upload, iframe handling, multi-tab)
- 失败诊断步骤 (5 steps: screenshot + console, check network requests, check wait conditions, rerun to confirm flaky, fix + rerun + full regression)

**Part II: Dev-Flow E2E 执行** — Keep existing content (Read phases/08-e2e.md, 7-stage process, platform adaptation, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm 5 writing principles and 10 Playwright patterns are referenced.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow:e2e/SKILL.md"
git commit -m "docs: rewrite dev-flow:e2e with E2E testing methodology"
```

---

### Task 11: Rewrite dev-flow:commit SKILL.md

**Files:**
- Rewrite: `skills/dev-flow:commit/SKILL.md` (~50 → ~150 lines)

**Sources:** No superpowers source. Dev-flow specific.

- [ ] **Step 1: Read current file and phase file**

Read current `skills/dev-flow:commit/SKILL.md`. Read `phases/10-commit.md` for context.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: 原子提交原则** — Including:
- 分组策略 (6 layers in dependency order): .gitignore → DDL → 后端核心 (Domain→Mapper→Service→Controller) → 前端 (API→组件→路由) → 集成 (配置文件、环境变量) → E2E 测试
- 提交信息规范: `{type}({scope}): {description}` — type (feat/fix/refactor/test/docs/chore), scope (模块名 from design-doc), description (concise)
- 每次提交前检查 (4 items): git diff --cached review, no sensitive data, no extra files, compilation passes
- 不自动 push — commit 后提示用户确认

**Part II: Dev-Flow 提交执行** — Keep existing content (Read phases/10-commit.md, execution steps, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm 6-layer grouping strategy and commit message format.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow:commit/SKILL.md"
git commit -m "docs: rewrite dev-flow:commit with atomic commit grouping strategy"
```

---

### Task 12: Modify dev-flow:update SKILL.md

**Files:**
- Modify: `skills/dev-flow:update/SKILL.md` (~40 → ~80 lines)

**Sources:** None (minor enhancement).

- [ ] **Step 1: Read current file**

Read current `skills/dev-flow:update/SKILL.md`.

- [ ] **Step 2: Add version check details**

Add after the existing execution steps:
- 版本检查详细流程: Read package.json version → git fetch tags → compare → show CHANGELOG if newer
- CHANGELOG 展示规则: 显示最近 3 个版本的变更摘要
- 本地数据保留: git pull 不会覆盖 `.dev-flow/learnings.md` / `.dev-flow/metrics.md` / `.dev-flow/config.md`

- [ ] **Step 3: Commit**

```bash
git add "skills/dev-flow:update/SKILL.md"
git commit -m "docs: enhance dev-flow:update with version check and data preservation details"
```

---

### Task 13: Rewrite dev-flow:submit-learnings SKILL.md

**Files:**
- Rewrite: `skills/dev-flow:submit-learnings/SKILL.md` (~45 → ~120 lines)

**Sources:** SRC-writing-skills (655 lines, simplified extraction)

- [ ] **Step 1: Read current file and reference**

Read current `skills/dev-flow:submit-learnings/SKILL.md`. Read `references/learning-pipeline.md` for context.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: 经验提取原则** — Including:
- 提取触发条件 (4 items: ≥10 min root cause, plan vs actual deviation, new business rule/pattern discovered, subagent fallback triggered)
- 提取格式: `| {phase-NN} | {YYYY-MM-DD} | {一句话经验} | {触发场景} | {预防措施} |`
- 去重规则 (4 cases): same semantics → skip, partial overlap → merge with new details, fully new → append, conflict → new replaces old (keep old summary in history)
- 不硬凑: "没什么特别的" → 不记录（垃圾数据稀释好数据）

**Part II: Dev-Flow 学习提交执行** — Keep existing content (Read phases/12-submit-learnings.md, PR creation flow, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm 4 trigger conditions and 4 dedup rules are present.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow:submit-learnings/SKILL.md"
git commit -m "docs: rewrite dev-flow:submit-learnings with experience extraction principles"
```

---

### Task 14: Modify dev-flow:test-doc SKILL.md

**Files:**
- Modify: `skills/dev-flow:test-doc/SKILL.md` (~50 → ~80 lines)

**Sources:** None (format alignment only).

- [ ] **Step 1: Read current file**

Read current `skills/dev-flow:test-doc/SKILL.md`.

- [ ] **Step 2: Align format**

Ensure the file follows the unified template structure (frontmatter → title → 前置检查 → 项目配置 → Part I/II → 完成动作). Add any missing sections from the template. Content is essentially unchanged — this is format alignment only.

- [ ] **Step 3: Commit**

```bash
git add "skills/dev-flow:test-doc/SKILL.md"
git commit -m "docs: align dev-flow:test-doc format with unified template structure"
```

---

## Plan Self-Review

**1. Spec coverage check:**

| Spec Section | Task |
|---|---|
| §3 Integration principles | Applied in all tasks |
| §4 _common.md | Task 1 |
| §5.1 design | Task 2 |
| §5.2 review | Task 5 |
| §5.3 plan | Task 6 |
| §5.4 worktree | Task 7 |
| §5.5 implement | Task 3 |
| §5.6 code-review | Task 4 |
| §5.7 e2e | Task 10 |
| §5.8 verify | Task 9 |
| §5.9 merge-verify | Task 8 |
| §5.10 commit | Task 11 |
| §5.11 update | Task 12 |
| §5.12 submit-learnings | Task 13 |
| §5.13 test-doc | Task 14 |
| §7 Unchanged files | Not touched ✓ |
| §8 Implementation order | Task 1 first, then 2-14 ✓ |

**2. Placeholder scan:** No TBD, TODO, "implement later", or vague descriptions. Each task has specific content items listed.

**3. Type consistency:** All file paths use consistent notation (`skills/dev-flow:{phase}/SKILL.md` format). Source references use consistent SRC-* IDs defined in the source map.

No gaps found. Plan is complete.
