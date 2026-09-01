---
name: dev-flow:review
description: "动态专家评审设计文档（CTO+PM+架构师+审计 基底 + 技术域 + AI by config）。Triggers: '/dev-flow:review', '评审设计', 'design review'. Merge: superpowers:dispatching-parallel-agents v5.1.0 + requesting-code-review v5.1.0 + dev-flow phase 02."
version: "3.1.0"
phase_index_ref: "phases/_index.yaml#02"
---

# Review: 设计文档评审

> 合并自 superpowers:dispatching-parallel-agents + requesting-code-review + dev-flow phase 02

## 前置检查

- 验证 flow-state 中 Phase 01 (design) = completed
- 前置不满足 → 提示先做 design / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

## Part I: 并行专家调度（来自 superpowers:dispatching-parallel-agents）

### 核心原则

你将任务委派给专门的 agent，它们拥有隔离的上下文。通过精确构造指令和上下文，确保它们保持聚焦并成功完成任务。它们不应继承你的会话上下文或历史 — 你构造的正是它们需要的内容。这也保留了你自己的上下文用于协调工作。

当有多个不相关的审查维度时，串行调查浪费时间。每个调查是独立的，可以并行发生。

**核心原则：** 每个独立问题域派一个 agent。让他们并发工作。

### 何时使用

- 3+ 个审查维度且相互独立
- 每个 dimension 可独立理解，无需其他 dimension 的上下文
- Agent 之间不会相互干扰

**不使用：**
- 维度相关（修一个可能影响另一个）
- 需要完整系统状态才能理解
- 还不知道什么坏了（探索性）
- Agent 会相互干扰（编辑相同文件）

### 调度模式

#### 1. 识别独立域

按审查维度分组。每个 domain 独立 — 修复一个不影响另一个的审查。

#### 2. 构造聚焦的 Agent Prompt

每个 agent 获得：
- **Specific scope:** 一个维度
- **Clear goal:** 审查什么
- **Constraints:** 不改其他维度
- **Expected output:** 问题列表 + 严重级别

#### 3. 并行派发

所有 agent 同时运行。

#### 4. 汇总整合

当 agent 返回：
- 读取每个 summary
- 检查修复是否冲突
- 汇总所有结果

### Agent Prompt 质量标准

| 好 | 差 |
|---|---|
| "审查 Controller 层的 API 设计一致性" | "审查所有代码" |
| 附上设计文档 + 具体范围 | 无上下文，"去审查" |
| "返回：按 Critical/Important/Minor 分组的问题清单" | "修复问题" |

### Key Benefits

1. **并行化** — 多个调查同时发生
2. **聚焦** — 每个 agent 窄范围，更少上下文追踪
3. **独立性** — Agent 不相互干扰
4. **速度** — 3 个问题在 1 个问题的时间内解决

## Part II: 审查发起（来自 superpowers:requesting-code-review）

### 审查时机

- 设计文档完成后（必须）
- 重大功能实现后（建议）

### 发起原则

1. 明确审查范围（scope: design / full）
2. 提供完整的设计文档和上下文
3. 指定期望的审查维度

## Part III: Dev-Flow 设计评审执行

### 执行步骤

Read `{skill_base}/phases/02-review.md`，按指令执行：
1. **Load Design Document** — Read design-doc
2. **Load Review Templates** — Read `{skill_base}/prompts/review-{role}.md`
3. **Determine Expert Panel** — 按 `{skill_base}/helpers/expert-selector.md` 动态选专家：
   - standard: 基底（CTO + PM + architect + audit）+ 技术域（按设计层）+ ai-architect（若 `ai.enabled`），1 轮并行
   - full: 同 standard 专家集，2 轮（第 2 轮交叉验证）
   - quick: 跳过（Router 规定 quick 不做设计评审）
4. **Parallel Expert Dispatch** — 按 Part I 的调度模式并行派发
5. **Aggregate Results** — 按严重级别分组（Critical / Important / Minor）
6. **Auto-Fix Loop** — Critical 自动修复（最多 3 轮）
7. **Full Preset Round 2** — preset=full 时：交叉验证（architect 审 backend 的修复，backend 审 frontend 的修复等），确保修复未引入新问题
8. **Update Flow State** — Phase 02 → completed
9. **Capture Learning** — 记录审查经验

专家模板按 selector 结果读取（`ai.enabled` 时含 AI 角色）：基底 `review-cto` / `review-pm` / `review-architect` / `review-audit`；技术域 `review-backend` / `review-frontend` / `review-database`；AI `review-ai-architect`。

### 平台适配

| 平台 | Agent 调用 | 用户提问 |
|------|-----------|----------|
| Claude Code | `Agent(subagent_type, prompt)` | `AskUserQuestion` |
| Codex | `spawn_agent(prompt)` | 直接输出等待回复 |
| Gemini CLI | 子 agent（如可用） | 直接输出等待回复 |
| Copilot/Cursor | 串行执行 | 直接输出等待回复 |

未启用 `multi_agent` 时，选中的专家降级为串行执行，功能不丢失。

### 完成动作

Read `{skill_base}/phases/_common.md §update-flow-state`
Read `{skill_base}/phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:test-doc`
