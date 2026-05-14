---
name: dev-flow:code-review
description: "4专家并行审查git diff，Critical自动修复。Triggers: '/dev-flow:code-review', '审查代码', 'code review', 'review code'. 可在任意阶段手动触发。Merge: superpowers:requesting-code-review v5.1.0 + dispatching-parallel-agents v5.1.0 + receiving-code-review v5.1.0 + dev-flow phase 07."
version: "2.0.0"
---

# Code-Review: 代码审查

> 合并自 superpowers:requesting-code-review + dispatching-parallel-agents + receiving-code-review + dev-flow phase 07
> 可在任意阶段手动触发，不要求前置阶段完成。

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## Part I: Requesting Code Review（来自 superpowers:requesting-code-review）

### 审查发起原则

1. 明确审查范围（scope: code / design / full）
2. 提供完整的 diff 和上下文
3. 指定期望的审查维度

## Part II: Receiving Code Review（来自 superpowers:receiving-code-review）

### 处理审查反馈

1. **逐条处理** Critical → Important → Minor
2. **Critical 必须修复**，不跳过
3. **Important 建议修复**，不修复需说明理由
4. **Minor 记录不阻塞**
5. 修复后重审直到通过

## Part III: Parallel Agent Dispatch（来自 dispatching-parallel-agents）

### 并行调度

4 专家按改动类型并行 dispatch：

| Preset | Experts |
|--------|---------|
| quick | 1 view（按改动类型选最相关） |
| standard | 2-3 views |
| full | 4 views（architect + backend + frontend + database） |

## 执行步骤

Read `phases/07-code-review.md`，按指令执行：

1. **Get Git Diff** — 确定基准 SHA，获取完整 diff
2. **Load Review Templates** — Read `prompts/review-{role}.md`
3. **Graph Pre-screening** — 如图谱工具可用，预筛高风险区域
4. **Parallel Expert Dispatch** — 按预设确定参与专家
5. **Aggregate Results** — 按严重级别分组
6. **Auto-Fix Loop** — Critical 自动修复（最多 3 轮）
7. **Update Flow State** — Phase 07 → completed
8. **Capture Learning** — 记录审查经验

### 使用模板

- `prompts/review-architect.md`
- `prompts/review-backend.md`
- `prompts/review-frontend.md`
- `prompts/review-database.md`

### 平台适配

| 平台 | Agent 调用 | 用户提问 |
|------|-----------|----------|
| Claude Code | `Agent(subagent_type, prompt)` | `AskUserQuestion` |
| Codex | `spawn_agent(prompt)` | 直接输出等待回复 |
| Gemini CLI | 子 agent（如可用） | 直接输出等待回复 |
| Copilot/Cursor | 串行执行 | 直接输出等待回复 |

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 建议下一步（preset 感知）：
- quick preset → `/dev-flow:commit`
- standard/full preset → `/dev-flow:e2e`
- 无 preset → `/dev-flow:e2e`（默认推荐）
