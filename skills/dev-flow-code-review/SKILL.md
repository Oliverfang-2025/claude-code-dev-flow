---
name: dev-flow:code-review
description: "动态专家并行审查git diff（基底 architect+audit + 技术域/devops/AI 按 diff），Critical自动修复。Triggers: '/dev-flow:code-review', '审查代码', 'code review', 'review code'. 可在任意阶段手动触发。Merge: superpowers:requesting-code-review v5.1.0 + dispatching-parallel-agents v5.1.0 + receiving-code-review v5.1.0 + dev-flow phase 07."
version: "2.2.1"
phase_index_ref: "phases/_index.yaml#07"
---

# Code-Review: 代码审查

> 合并自 superpowers:requesting-code-review + dispatching-parallel-agents + receiving-code-review + dev-flow phase 07
> 可在任意阶段手动触发，不要求前置阶段完成。

## 项目配置

Read `.dev-flow/config.md`，缓存 config。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

## Part I: 审查发起（来自 superpowers:requesting-code-review）

### 审查时机

**必须审查：**
- subagent-driven 模式下每个 task 后
- 重大功能完成后
- 合并到 main 前

**建议审查：**
- 卡住时（新视角）
- 重构前（baseline 检查）
- 修复复杂 bug 后

### 发起流程

1. **获取 git SHAs:**
   ```bash
   BASE_SHA=$(git rev-parse HEAD~1)  # or origin/main
   HEAD_SHA=$(git rev-parse HEAD)
   ```

2. **派发 code reviewer subagent** — 使用完整 diff + 上下文构造 prompt

3. **对反馈采取行动：**
   - Critical → 立即修复
   - Important → 前进前修复
   - Minor → 记录不阻塞
   - 审查者错误 → 用技术理由 push back

## Part II: 接收审查反馈（来自 superpowers:receiving-code-review）

### 核心原则

代码审查需要技术评估，不是情感表演。

**验证后再实施。先问再假设。技术正确性高于社交舒适。**

### 六步响应模式

```
收到审查反馈时：

1. READ: 完整阅读反馈，不反应
2. UNDERSTAND: 用自己的话重述需求（或提问）
3. VERIFY: 对照代码库实际验证
4. EVALUATE: 对这个代码库技术合理吗？
5. RESPOND: 技术性确认或有理由的 push back
6. IMPLEMENT: 一次一个 item，每个单独测试
```

### 禁止的响应

**绝不：**
- "You're absolutely right!" (explicit CLAUDE.md violation)
- "Great point!" / "Excellent feedback!" (表演性的)
- "Let me implement that now" (在验证之前)

**取而代之：**
- 重述技术需求
- 提澄清问题
- 用技术理由 push back
- 直接开始工作（行动 > 言语）

### 处理不清晰的反馈

```
如果有任何 item 不清楚：
  停止 — 不要实施任何东西
  对不清楚的 item 提问

为什么：item 之间可能有关联。部分理解 = 错误实施。
```

**示例：**
```
用户: "修复 1-6"
你理解 1,2,3,6。4,5 不清楚。

❌ 错误：先做 1,2,3,6，之后问 4,5
✅ 正确："我理解 1,2,3,6。4 和 5 需要澄清后才开始。"
```

### 来源区分处理

#### 来自用户
- 信任 → 理解后实施
- scope 不清仍要问
- 不做表演性赞同
- 跳到行动或技术性确认

#### 来自外部审查者
```
实施前检查：
  1. 对这个代码库技术正确吗？
  2. 破坏现有功能吗？
  3. 当前实现有历史原因吗？
  4. 所有平台/版本都能用吗？
  5. 审查者理解完整上下文吗？

如果建议看起来有问题：
  用技术理由 push back

如果无法轻松验证：
  "我无法在没有 [X] 的情况下验证这个。应该 [调查/提问/继续]？"

如果和用户之前的架构决策冲突：
  停止，先和用户讨论
```

### YAGNI 检查

```
如果审查者建议 "properly implement"：
  grep 代码库的实际使用

  未使用 → "这个 endpoint 没被调用。删掉？" (YAGNI)
  有使用 → 才实施
```

### 实施顺序

```
多 item 反馈：
  1. 先澄清所有不清楚的
  2. 然后按这个顺序实施：
     - 阻塞问题（破坏、安全）
     - 简单修复（拼写、import）
     - 复杂修复（重构、逻辑）
  3. 每个修复单独测试
  4. 确认无回归
```

### 何时 Push Back

在这些情况下 push back：
- 建议破坏现有功能
- 审查者缺少完整上下文
- 违反 YAGNI（未使用的功能）
- 对这个技术栈不正确
- 有遗留/兼容原因
- 和用户之前的架构决策冲突

**如何 push back：**
- 用技术理由，不用防御
- 提具体问题
- 引用工作中的测试/代码
- 涉及架构层面时让用户参与

### 正确承认反馈的方式

当反馈确实正确时：
```
✅ "Fixed. [简要描述改了什么]"
✅ "Good catch - [具体问题]. Fixed in [位置]."
✅ [直接修，在代码中展示]

❌ "You're absolutely right!"
❌ "Great point!"
❌ "Thanks for catching that!"
❌ "Thanks for [anything]"
❌ 任何感谢表达
```

**为什么不感谢：** 行动说话。直接修。代码本身展示你听到了反馈。

**如果你正要写 "Thanks"：** 删掉它。改为陈述修复。

### 推翻自己的 Push Back

如果你 push back 后发现错了：
```
✅ "You were right - I checked [X] and it does [Y]. Implementing now."
✅ "Verified this and you're correct. My initial understanding was wrong because [reason]. Fixing."

❌ 长篇道歉
❌ 辩解为什么 push back
❌ 过度解释
```

事实性陈述纠正，然后继续。

## Part III: 并行专家调度

（完整流程见 `dev-flow:review` Part I。此处为核心表。）

按 `{skill_base}/helpers/expert-selector.md` 动态选专家并行 dispatch：

| Preset | Experts |
|--------|---------|
| quick | 1 view（按 diff 选最相关单一技术域，或 audit） |
| standard | architect + audit + 技术域（按 diff）+ devops/AI（若相关） |
| full | 全相关专家（基底 + 技术域 + devops + AI）+ Critical 修复后 1 轮抽查 |

### Agent Prompt 结构要求

好的 agent prompt：
1. **聚焦** — 一个清晰的问题域
2. **自包含** — 理解问题所需的所有上下文
3. **明确输出** — agent 应该返回什么？

```
❌ 太宽泛："Fix all the tests"
✅ 具体："Fix the 3 failing tests in src/agents/agent-tool-abort.test.ts: [列出具体失败]"
```

## Part IV: Dev-Flow 代码审查执行

### 执行步骤

Read `{skill_base}/phases/07-code-review.md`，按指令执行：

1. **Get Git Diff** — 确定基准 SHA，获取完整 diff
2. **Load Review Templates** — Read `{skill_base}/prompts/review-{role}.md`
3. **Graph Pre-screening** — 如图谱工具可用，预筛高风险区域
4. **Parallel Expert Dispatch** — 按预设确定参与专家
5. **Aggregate Results** — 按严重级别分组
6. **Auto-Fix Loop** — Critical 自动修复（最多 3 轮）
7. **Full Preset Spot-Check** — preset=full 时：Critical 修复完成后，派 2 位专家（architect + 最相关领域）抽查修复区域，确认无回归
8. **Update Flow State** — 编排模式（flow-state 有 preset）→ Phase 07 → completed；独立触发（无 preset）→ 不更新 flow-state 的 Phase 编号
9. **Capture Learning** — 记录审查经验

### 使用模板

- `prompts/review-architect.md`
- `prompts/review-backend.md`
- `prompts/review-frontend.md`
- `prompts/review-database.md`
- `prompts/review-audit.md`

### 平台适配

| 平台 | Agent 调用 | 用户提问 |
|------|-----------|----------|
| Claude Code | `Agent(subagent_type, prompt)` | `AskUserQuestion` |
| Codex | `spawn_agent(prompt)` | 直接输出等待回复 |
| Gemini CLI | 子 agent（如可用） | 直接输出等待回复 |
| Copilot/Cursor | 串行执行 | 直接输出等待回复 |

### 完成动作

Read `{skill_base}/phases/_common.md §update-flow-state`
Read `{skill_base}/phases/_common.md §capture-learning`

输出完成信息 + 建议下一步（preset 感知）：
- quick preset → `/dev-flow:commit`
- standard/full preset → `/dev-flow:e2e`
- 无 preset → `/dev-flow:e2e`（默认推荐）
