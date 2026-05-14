---
name: dev-flow:design
description: "交互式需求梳理，产出13章设计文档。Triggers: '/dev-flow:design', '需求梳理', '设计', '从设计开始', 'design', '新功能', '新模块'. Merge: superpowers:brainstorming v5.1.0 + dev-flow phase 01."
version: "2.0.0"
---

# Design: 需求梳理与设计文档

> 合并自 superpowers:brainstorming v5.1.0 + dev-flow phase 01

## 前置检查

- flow-state 文件存在（本阶段创建新的）
- 无其他活跃 flow-state（或用户确认新建）

## 项目配置

Read `.dev-flow/config.md`，缓存 config。后续占位符按 config 替换。

## Part I: Brainstorming（来自 superpowers:brainstorming）

在任何创意工作之前，先充分探索用户意图、需求和设计。

### 1. 探索意图

不要跳到实现。先问清楚：
- 用户想要什么？
- 为什么要做？
- 给谁用？
- 成功标准是什么？
- 有什么约束？

### 2. 探索需求

- 功能边界（做什么 / 不做什么）
- 用户角色和使用场景
- 与现有系统的交互点
- 非功能性需求（性能、安全、可维护性）

### 3. 探索设计

- 至少考虑 2 个方案
- 比较权衡（复杂度、风险、时间）
- 推荐方案并说明理由
- 用户确认后再进入文档编写

### 4. 关键原则

- **不假设**：不确定就问
- **不过度设计**：解决当前问题，不预测未来
- **不跳过**：即使看似简单，也走完探索流程
- **1% 原则**：有不确定的地方就确认

## Part II: Design Document（dev-flow 增量）

### 执行步骤

Read `phases/01-design.md`，按指令执行：

1. **Initialize Flow State** — 创建 `PLAN/YYYYMMDD_NN_xxx-flow-state.md`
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
