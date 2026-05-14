---
name: dev-flow:review
description: "4专家并行评审设计文档。Triggers: '/dev-flow:review', '评审设计', 'design review'. Merge: superpowers:requesting-code-review v5.1.0 + dispatching-parallel-agents v5.1.0 + dev-flow phase 02."
version: "2.0.0"
---

# Review: 设计文档评审

> 合并自 superpowers:requesting-code-review + dispatching-parallel-agents + dev-flow phase 02

## 前置检查

- 验证 flow-state 中 Phase 01 (design) = completed
- 前置不满足 → 提示先做 design / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## 并行调度（来自 dispatching-parallel-agents）

4 专家并行审查时，遵循并行调度原则：

1. 每个专家独立执行，不共享中间状态
2. 使用 `Agent()` 或等效并行机制
3. 不支持并行的平台 → 串行逐个执行
4. 每个专家接收：review prompt + 设计文档全文 + 角色定位

## 执行步骤

Read `phases/02-review.md`，按指令执行：

1. **Load Context** — 确认 Phase 01 completed，加载设计文档
2. **Load Review Templates** — Read `prompts/review-architect.md` 等 4 个模板
3. **Parallel Dispatch** — 4 专家并行：架构 / 后端 / 前端 / 数据库
4. **Aggregate Results** — 按 Critical / Important / Minor 分组
5. **Handle Results** — 自动修复循环（最多 3 轮）
6. **Update Flow State** — Phase 02 → completed
7. **Capture Learning** — 记录评审经验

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

输出完成信息 + 建议下一步: `/dev-flow:test-doc`
