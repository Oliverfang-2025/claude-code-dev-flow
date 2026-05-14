# Dev-Flow v2.0 Skill Content Enhancement Design

**Date**: 2026-05-14
**Status**: Approved
**Scope**: 将 13 个子 skill 的 SKILL.md 从骨架升级为完整可执行指令文档，整合 superpowers 方法论（3207 行）+ dev-flow 独有逻辑。

## 1. 问题诊断

### 1.1 核心问题

13 个子 skill 的 SKILL.md 声称合并了 superpowers 内容，但实际只写了章节标题和几行摘要（~5% 内容），等于只建了骨架没有填肉。一个没见过 superpowers 的用户看到这些 skill 根本不知道该怎么做。

### 1.2 数据对比

| Skill | 声称合并 | 原始行数 | 实际写入行数 | 缺失率 |
|-------|---------|---------|------------|--------|
| `dev-flow:design` | brainstorming (164) | 164 | ~20 | 88% |
| `dev-flow:implement` | TDD(371) + executing(70) + subagent(279) | 720 | ~30 | 96% |
| `dev-flow:code-review` | requesting(103) + dispatching(182) + receiving(213) | 498 | ~25 | 95% |
| `dev-flow:plan` | writing-plans (152) | 152 | ~15 | 90% |
| `dev-flow:review` | dispatching(182) + requesting(103) | 285 | ~20 | 93% |
| `dev-flow:worktree` | using-git-worktrees (215) | 215 | ~15 | 93% |
| `dev-flow:merge-verify` | finishing-branch (251) | 251 | ~15 | 94% |

### 1.3 具体缺失

- **dev-flow:design**：brainstorming 的逐步提问流程、方案对比、spec 自审、scope 评估全丢
- **dev-flow:implement**：TDD 完整循环（Red-Green-Refactor）、测试质量标准、rationalization 表、subagent 调度模式、状态处理全丢
- **dev-flow:code-review**：receiving-code-review 的反馈处理流程（6 步响应、禁止响应、YAGNI 检查、push back 规则）完全缺失
- **dev-flow:plan**：writing-plans 的粒度定义、禁止占位符列表、类型一致性检查全丢
- **dev-flow:worktree**：4 步检测/创建/设置/验证流程、安全验证、Quick Reference 表全丢
- **dev-flow:merge-verify**：finishing-branch 的 4 选项菜单、provenance 检查、cleanup 规则全丢
- **`_common.md`**：verification-before-completion 和 systematic-debugging 的完整流程只有 outline

## 2. 方案选择

### 2.1 已排除：全量内嵌（方案 A）

把 superpowers 原文全部写入各 SKILL.md，不依赖外部文件引用。

排除理由：
- 文件巨大（design 500+ 行，implement 800+ 行）
- 13 个 skill 间大量重复（_common.md 共享逻辑）
- 后续维护需同步修改多处

### 2.2 采纳：分层整合（方案 B）

保持 `SKILL.md → phases/ → _common.md` 分层架构，SKILL.md 从骨架升级为完整可执行指令文档。

- **SKILL.md** = superpowers 方法论（全文精炼嵌入）+ 执行入口（指向 phases/）
- **phases/*.md** = dev-flow 独有执行步骤（保持不变，已经很详细）
- **phases/_common.md** = 共享逻辑（嵌入 verification + debugging 原文）

## 3. 整合原则（所有 skill 统一遵循）

1. **精炼不删减** — 去掉平台专有指令（"Announce at start"、superpowers 子 skill 引用等），保留核心方法论（流程、决策树、anti-pattern、red flag）
2. **dev-flow 术语适配** — "human partner" → "用户"，"Save to docs/superpowers/" → "Save to PLAN/"，模型选择策略保留但不硬编码模型名
3. **去重下沉** — 多个 skill 共用的能力（verification、debugging、learning）完整版只在 `_common.md`，各 SKILL.md 用 `Read phases/_common.md §xxx` 引用
4. **中英混合** — 指导性原则用中文（和 dev-flow 现有风格一致），代码/命令/anti-pattern 保持英文原文
5. **统一模板结构** — 每个 SKILL.md 遵循：

```
frontmatter
# 标题
> 来源说明
## 前置检查
## 项目配置
## Part I: 方法论（superpowers 精炼）
## Part II: 执行步骤（dev-flow 增量）
## 完成动作
```

## 4. `phases/_common.md` 改造

当前 142 行 → 目标 ~350 行。

### 4.1 §gate-verification 增强

嵌入 verification-before-completion (139 行) 核心内容：

- **Iron Law**：没有运行验证命令就不能声称完成
- **Gate Function**：IDENTIFY → RUN → READ → VERIFY → CLAIM 五步流程
- **常见声称 vs 必要证据**对照表：

| Claim | Requires | Not Sufficient |
|-------|----------|----------------|
| Tests pass | Test command output: 0 failures | Previous run, "should pass" |
| Build succeeds | Build command: exit 0 | Linter passing, logs look good |
| Bug fixed | Test original symptom: passes | Code changed, assumed fixed |
| Requirements met | Line-by-line checklist | Tests passing |

- **Red Flags**：使用 "should/probably/seems to" 时 STOP
- **Rationalization Prevention**对照表（8 项）

### 4.2 §error-handling-pattern 增强

嵌入 systematic-debugging (296 行) 核心内容：

- **Iron Law**：没有找到根因就不能提修复
- **四阶段流程**：

| Phase | Key Activities | Success Criteria |
|-------|---------------|------------------|
| 1. Root Cause | Read errors, reproduce, check changes, gather evidence | Understand WHAT and WHY |
| 2. Pattern | Find working examples, compare | Identify differences |
| 3. Hypothesis | Form theory, test minimally | Confirmed or new hypothesis |
| 4. Implementation | Create test, fix, verify | Bug resolved, tests pass |

- **多组件诊断**：在每个组件边界添加日志，逐层定位失败层
- **3+ 失败规则**：3 次修复失败 → 质疑架构，和用户讨论
- **Common Rationalizations** 对照表（8 项）
- **Red Flags** 列表

## 5. 各 Skill 改造设计

### 5.1 dev-flow:design（Phase 01）

当前 ~60 行 → 目标 ~280 行。

**来源**：superpowers:brainstorming (164 行) + phases/01-design.md (107 行)

**Part I: 需求探索（来自 brainstorming）**

核心原则：
- 禁止跳到实现，先充分探索
- "Too Simple" anti-pattern：即使配置修改也走完探索流程
- 不假设：不确定就问

9 步 checklist：
1. 探索项目上下文 — 检查文件、文档、最近提交
2. 评估范围 — 多子系统则先分解，不要在一个 spec 里塞所有东西
3. 逐一提问 — 每次 1 个问题，优先多选；聚焦：目的、约束、成功标准
4. 提出 2-3 个方案 — 附权衡分析 + 推荐
5. 分段呈现设计 — 按复杂度缩放（简单几句话，复杂 200-300 字）；每段问"到目前为止对吗？"
6. 设计隔离性 — 每个单元回答：做什么、怎么用、依赖什么
7. 现有代码库 — 先探索现有结构，遵循已有模式；发现影响当前工作的问题时包含针对性改进；不提议无关重构
8. 设计获批后 → 写 spec 文档
9. Spec 自审 — 4 项检查：Placeholder 扫描、内部一致性、范围检查、歧义检查

HARD-GATE：完成 spec 并通过自审后，让用户审阅。用户批准前不得进入实现。

**Part II** 保持现有 phases/01-design.md 引用不变。

### 5.2 dev-flow:review（Phase 02）

当前 ~50 行 → 目标 ~250 行。

**来源**：superpowers:dispatching-parallel-agents (182 行) + superpowers:requesting-code-review (103 行) + phases/02-review.md (149 行)

**Part I: 并行专家调度（来自 dispatching-parallel-agents）**

核心原则：
- 每个 agent 获得精确构造的上下文，不继承会话历史
- 一个 agent 一个独立问题域，让他们并发工作

调度模式：
1. 识别独立域 — 按审查维度分组
2. 构造聚焦的 agent prompt — 每个 agent：Specific scope / Clear goal / Constraints / Expected output
3. 并行派发
4. 汇总整合 — 读取每个 summary，检查冲突，汇总

Agent Prompt 质量标准表 + Real Example。

**Part II: 审查发起（来自 requesting-code-review）**

审查时机：设计文档完成后（必须）、重大功能实现后（建议）。
发起原则：明确范围、提供完整上下文、指定期望维度。

**Part III** 保持现有 phases/02-review.md 引用，增加 preset 感知的专家选择。

### 5.3 dev-flow:plan（Phase 04）

当前 ~55 行 → 目标 ~220 行。

**来源**：superpowers:writing-plans (152 行) + phases/04-plan.md (125 行)

**Part I: 计划编写规范（来自 writing-plans）**

核心假设：执行者是能力强的开发者，但对工具集和问题域零了解、不太懂好测试设计。

关键内容：
- 范围检查：多子系统 → 拆分多个 plan
- 文件结构映射：写 task 前先列出所有文件和职责
- Task 粒度：每步 = 一个动作（2-5 分钟）
- 计划文档头部：Goal / Architecture / Tech Stack
- Task 结构：Files + Steps（带复选框、实际代码）+ Commit 命令

禁止的占位符（7 项）：
1. "TBD" / "TODO" / "implement later" / "fill in details"
2. "Add appropriate error handling" / "handle edge cases"（泛指）
3. "Write tests for the above"（不带实际测试代码）
4. "Similar to Task N"（必须重复代码）
5. 描述做什么但不展示怎么做
6. 引用未在任何 Task 中定义的类型/函数/方法

自审 3 步清单：
1. Spec 覆盖度：每个 requirement → 能指向一个 task？
2. 占位符扫描：搜索禁止模式
3. 类型一致性：跨 task 函数签名比对（clearLayers() vs clearFullLayers()）

**Part II** 保持现有 phases/04-plan.md 引用。

### 5.4 dev-flow:worktree（Phase 05）

当前 ~60 行 → 目标 ~250 行。

**来源**：superpowers:using-git-worktrees (215 行) + phases/05-worktree.md (118 行)

**Part I: Worktree 管理（来自 using-git-worktrees）**

核心原则：先检测已有隔离 → 再用原生工具 → 最后 git fallback。永远不要和 harness 对着干。

Step 0: 检测已有隔离
- GIT_DIR != GIT_COMMON（且不是 submodule）→ 已在 worktree → 跳到环境初始化
- Submodule 检测：git rev-parse --show-superproject-working-tree

Step 1: 创建隔离工作区
- 1a. 原生工具优先（Claude Code: EnterWorktree）
- 1b. Git Worktree Fallback：目录选择优先级（4 级）+ 安全验证（git check-ignore）

Step 3: 项目设置（自动检测 npm/cargo/pip/go + dev-flow config）

Step 4: 验证干净基线（跑测试确认工作区干净）

Quick Reference 表（11 种场景对应动作）+ 常见错误表（4 项）。

**Part II** 保持现有 phases/05-worktree.md 引用。

### 5.5 dev-flow:implement（Phase 06）

当前 ~70 行 → 目标 ~400 行。

**来源**：superpowers:tdd (371 行) + superpowers:subagent-driven-development (279 行) + superpowers:executing-plans (70 行) + phases/06-implement.md (130 行)

**Part I: 执行模式选择**

两种模式：
1. Subagent 模式（推荐）：每个 task 起新 subagent + 两阶段 review
2. 内联模式（降级）：当前会话按序执行，checkpoint 验证

模式判定流程图。

**Part II: TDD 规范（来自 test-driven-development）**

Iron Law：没有失败测试就不能写生产代码。

Red-Green-Refactor 循环（含 Good/Bad 代码示例）：
- RED：写最小测试 + Verify RED（必须确认失败）
- GREEN：最小实现 + Verify GREEN（必须确认通过）
- REFACTOR：清理，保持绿色

测试质量标准表 + Common Rationalizations 表（11 项）+ Red Flags 列表 + When Stuck 表。

**Part III: Subagent 执行模式（来自 subagent-driven-development）**

核心原则：新 subagent per task + 两阶段 review（spec 合规 → 代码质量）+ 连续执行不停顿。

每个 Task 的执行循环：
1. 派 implementer subagent
2. Subagent 有问题 → 回答后重新派发
3. Spec reviewer 检查合规性
4. Code quality reviewer 检查代码质量
5. 双审通过 → 标记完成

Subagent 状态处理表（DONE / DONE_WITH_CONCERNS / NEEDS_CONTEXT / BLOCKED）。

模型选择策略（机械/集成/架构 → 不同级别模型）。

Red Flags（10 项禁止行为）。

**Part IV: 内联执行模式（来自 executing-plans）**

流程：加载 plan → 批判性审查 → 逐 task 执行 → 遇阻塞停。

**Part V** 保持现有 phases/06-implement.md 引用。

### 5.6 dev-flow:code-review（Phase 07）

当前 ~65 行 → 目标 ~350 行。

**来源**：superpowers:requesting-code-review (103 行) + superpowers:receiving-code-review (213 行) + superpowers:dispatching-parallel-agents (182 行，精简引用) + phases/07-code-review.md (167 行)

**Part I: 审查发起（来自 requesting-code-review）**

审查时机（必须/建议）、发起流程（3 步）、反馈优先级（Critical/Important/Minor）。

**Part II: 接收审查反馈（来自 receiving-code-review）**

核心原则：验证后再实施。先问再假设。技术正确性高于社交舒适。

六步响应模式：READ → UNDERSTAND → VERIFY → EVALUATE → RESPOND → IMPLEMENT

禁止的响应："You're absolutely right!" / "Great point!" / "Thanks for catching that!" → 直接陈述修复内容。

处理不清晰反馈：有任何不清楚 → 停止，全部问清楚后再实施。

来源区分处理：
- 来自用户：信任但问不清晰的 scope
- 来自外部审查者：实施前检查 5 项（技术正确/不破坏现有/有历史原因/跨平台/上下文完整）

YAGNI 检查、实施顺序（阻塞→简单→复杂）、何时 Push Back（6 种情况）、正确承认方式、推翻自己的 Push Back。

**Part III: 并行专家调度**（精简版，完整版在 dev-flow:review）

**Part IV** 保持现有 phases/07-code-review.md 引用。

### 5.7 dev-flow:e2e（Phase 08）

当前 ~55 行 → 目标 ~200 行。无 superpowers 直接来源，补充 E2E 方法论。

**Part I: E2E 测试方法论**

测试优先级（P0/P1/P2）、编写原则（5 项）、10 个 Playwright 模式引用、失败诊断步骤（5 步）。

**Part II** 保持现有 phases/08-e2e.md 引用。

### 5.8 dev-flow:verify（Phase 08b）

当前 ~50 行 → 目标 ~180 行。

**来源**：superpowers:verification-before-completion (139 行，实例化版本)

**Part I: 验证原则（实例化版本）**

Iron Law + Gate Function 五步流程 + 业务验证特有的声称 vs 证据对照表（4 项）+ Rationalization Prevention 表。

**Part II** 保持现有 phases/08b-verify.md 引用。

### 5.9 dev-flow:merge-verify（Phase 09）

当前 ~55 行 → 目标 ~280 行。

**来源**：superpowers:finishing-a-development-branch (251 行) + phases/09-merge-verify.md (152 行)

**Part I: 完成开发分支（来自 finishing-a-development-branch）**

6 步流程：
1. 验证测试（不通过 → 停）
2. 检测环境（3 种状态 → 不同菜单）
3. 确定基准分支
4. 呈现选项（标准 4 选项 / 精简 3 选项）
5. 执行选择（4 种选项的详细执行步骤）
6. 清理工作区（Provenance 检查 + 仅选项 1、4 触发）

Quick Reference 表（4 选项 x 4 维度）+ 常见错误表（5 项）。

**Part II** 保持现有 phases/09-merge-verify.md 引用，merge 和 cleanup 改用 Part I 的完整流程。

### 5.10 dev-flow:commit（Phase 10）

当前 ~50 行 → 目标 ~150 行。无 superpowers 来源，补充分组策略。

**Part I: 原子提交原则**

分组策略（6 层依赖顺序）：.gitignore → DDL → 后端核心 → 前端 → 集成 → E2E 测试。

提交信息规范：`{type}({scope}): {description}`

每次提交前检查（4 项）：diff 审查、无敏感数据、无多余文件、编译通过。

不自动 push。

**Part II** 保持现有 phases/10-commit.md 引用。

### 5.11 dev-flow:update（Phase 11）

当前 ~40 行 → 目标 ~80 行。小幅补充版本检查逻辑、CHANGELOG 展示规则、本地学习数据保留说明。

### 5.12 dev-flow:submit-learnings（Phase 12）

当前 ~45 行 → 目标 ~120 行。

**Part I: 经验提取原则（精炼自 writing-skills）**

提取触发条件（4 项）、提取格式、去重规则（4 种情况）、不硬凑原则。

**Part II** 保持现有 phases/12-submit-learnings.md 引用。

### 5.13 dev-flow:test-doc（Phase 03）

当前 ~50 行 → 目标 ~80 行。无方法论合并，保持现有内容不变，仅做格式对齐。

## 6. 预计行数变化汇总

| 文件 | 改动前 | 改动后 | 增量 |
|------|--------|--------|------|
| `_common.md` | 142 | ~350 | +208 |
| `dev-flow:design` | ~60 | ~280 | +220 |
| `dev-flow:review` | ~50 | ~250 | +200 |
| `dev-flow:test-doc` | ~50 | ~80 | +30 |
| `dev-flow:plan` | ~55 | ~220 | +165 |
| `dev-flow:worktree` | ~60 | ~250 | +190 |
| `dev-flow:implement` | ~70 | ~400 | +330 |
| `dev-flow:code-review` | ~65 | ~350 | +285 |
| `dev-flow:e2e` | ~55 | ~200 | +145 |
| `dev-flow:verify` | ~50 | ~180 | +130 |
| `dev-flow:merge-verify` | ~55 | ~280 | +225 |
| `dev-flow:commit` | ~50 | ~150 | +100 |
| `dev-flow:update` | ~40 | ~80 | +40 |
| `dev-flow:submit-learnings` | ~45 | ~120 | +75 |
| **总计** | ~797 | ~3190 | +2393 |

## 7. 不改动的内容

以下文件保持不变：
- `phases/01-design.md` ~ `phases/12-submit-learnings.md`（执行步骤文件）
- `skills/dev-flow/SKILL.md`（主控 skill）
- `skills/using-dev-flow/SKILL.md`（引导 skill）
- `prompts/*.md`（模板文件）
- `verifiers/` / `patterns/` / `helpers/`（能力库）
- `references/`（参考文档）
- `state/`（状态模板）
- 所有平台入口文件（CLAUDE.md / GEMINI.md / AGENTS.md 等）

## 8. 实施顺序

1. `_common.md` — 先改共享层（所有 skill 依赖）
2. `dev-flow:design` — 最大单文件改动
3. `dev-flow:implement` — 最复杂（3 个 superpowers skill 合并）
4. `dev-flow:code-review` — 第二复杂
5. `dev-flow:review` — 和 code-review 共享内容
6. `dev-flow:plan` + `dev-flow:worktree` — 中等复杂度
7. `dev-flow:merge-verify` + `dev-flow:verify` — 中等复杂度
8. `dev-flow:e2e` + `dev-flow:commit` — 简单补充
9. `dev-flow:update` + `dev-flow:submit-learnings` + `dev-flow:test-doc` — 最小改动
