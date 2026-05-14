---
name: dev-flow:implement
description: "按计划执行代码修改，每模块编译验证。Triggers: '/dev-flow:implement', '实现', 'implement', '编码'. Merge: superpowers:executing-plans v5.1.0 + subagent-driven-development v5.1.0 + test-driven-development v5.1.0 + dev-flow phase 06."
version: "2.0.0"
---

# Implement: 代码实现

> 合并自 superpowers:executing-plans + subagent-driven-development + test-driven-development + dev-flow phase 06

## 前置检查

- 验证 flow-state 中 Phase 05 (worktree) = completed
- 前置不满足 → 提示先做 worktree / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## Part I: Test-Driven Development（来自 superpowers:tdd）

### TDD 循环

每个任务遵循：

1. **Write the failing test** — 先写测试，明确预期行为
2. **Run it to see it fail** — 确认测试框架正确
3. **Write minimal implementation** — 恰好让测试通过
4. **Run tests** — 确认绿色
5. **Refactor** — 清理，保持测试通过
6. **Commit** — 每个完整功能点提交

### 测试要求

- 测试验证行为，不验证实现细节
- 每个 edge case 单独的测试
- Mock 只用于外部依赖，不 mock 被测系统
- 测试名描述预期行为

## Part II: Executing Plans（来自 superpowers:executing-plans）

### 执行原则

1. 严格按计划顺序执行任务
2. 每个任务独立验证（编译/测试）
3. 发现计划不合理 → 停止并报告，不自作主张调整
4. 频繁提交（每完成一个独立功能点）

## Part III: Dev-Flow 模块验证（dev-flow 增量）

### 执行步骤

Read `phases/06-implement.md`，按指令执行：

1. **Environment Self-Check** — worktree 存在、环境变量、端口、编译
2. **Execute Tasks from Plan** — 按 plan-doc 任务清单逐项执行
   - DDL 优先，后端 Domain→Mapper→Service→Controller，前端 API→Views→Router
   - 每个模块编译验证
3. **Three-Layer Verification Gate** — 任务完整性 / 设计一致性 / 代码正确性
4. **Quality Gate Check** — 4 硬门全过才 commit
5. **Update Flow State** — Phase 06 → completed
6. **Capture Learning** — 记录实现经验

### 图谱工具降级

当 MCP 图谱工具（get_minimal_context / query_graph / detect_changes）不可用时：
→ 跳过图谱辅助步骤，用 `Grep` 替代调用链追踪。

### 平台适配

无专有工具依赖。所有操作通过 Read/Write/Edit/Bash/Glob/Grep 完成。

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:code-review`
