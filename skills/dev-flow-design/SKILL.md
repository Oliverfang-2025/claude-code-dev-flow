---
name: dev-flow:design
description: "交互式需求梳理，产出13章设计文档。Triggers: '/dev-flow:design', '需求梳理', '设计', '从设计开始', 'design', '新功能', '新模块'. Merge: superpowers:brainstorming v5.1.0 + dev-flow phase 01."
version: "2.2.1"
phase_index_ref: "phases/_index.yaml#01"
---

# Design: 需求梳理与设计文档

> 合并自 superpowers:brainstorming v5.1.0 + dev-flow phase 01

## 前置检查

- flow-state 文件存在（本阶段创建新的）
- 无其他活跃 flow-state（或用户确认新建）

## 项目配置

Read `.dev-flow/config.md`，缓存 config。后续占位符按 config 替换。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

## Part I: 需求探索（来自 superpowers:brainstorming）

在任何创意工作之前，先充分探索用户意图、需求和设计。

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

在深入提问之前评估范围：如果请求描述了多个独立子系统（如 "一个包含聊天、文件存储、计费和分析的平台"），立即标记。

不要花时间细化一个需要先分解的项目。帮助用户分解为子项目：
- 独立的部分是什么？
- 它们如何关联？
- 应该按什么顺序构建？

然后对第一个子项目走正常设计流程。每个子项目有自己的 spec → plan → implement 循环。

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

能在不读内部实现的情况下理解它吗？能改内部而不破坏消费者吗？如果不能，边界需要调整。

较小的、边界清晰的单元也更容易工作 — 你能更好地理解一次性能放入上下文的代码，当文件聚焦时你的编辑也更可靠。文件变大时，通常是它做了太多事情的信号。

#### 7. 现有代码库

- 先探索当前结构，遵循已有模式
- 现有代码有影响当前工作的问题（如文件太大、边界不清、职责纠缠）→ 作为设计的一部分包含针对性改进 — 就像一个好开发者改善他们工作中的代码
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

在设计获得用户批准之前，不得调用任何实施 skill、写代码、创建项目或采取任何实施行动。这适用于每个项目，无论感知的简单程度。

## Part II: 设计文档产出（dev-flow 增量）

### 执行步骤

Read `{skill_base}/phases/01-design.md`，按指令执行：

1. **Initialize Flow State** — 创建 `{{config.paths.plan_dir}}YYYYMMDD_NN_xxx-flow-state.md`
2. **Load Design Template** — Read `{skill_base}/prompts/design-template.md`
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

Read `{skill_base}/phases/_common.md §update-flow-state`
Read `{skill_base}/phases/_common.md §capture-learning`

输出完成信息 + 建议下一步（preset 感知）：
- quick preset → `/dev-flow:plan`
- standard/full preset → `/dev-flow:review`
- 无 preset → `/dev-flow:review`

### full 预设模式切换通知（Iron Law）

当 `flow-state` 中 `preset: full` 时，设计文档经用户确认后，**必须输出以下通知**：

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Phase 01: design 完成 — 设计文档已确认

📋 交互模式结束，进入无人值守执行模式。

接下来的阶段将自动按序执行：
  Phase 02 review → 03 test-doc → 04 plan → 05 worktree
  → 06 implement → 07 code-review → 08 e2e → 08b verify
  → 09 merge-verify → 10 commit

仅在以下情况暂停：
  • 阶段执行失败（BLOCKED）
  • 需要外部信息（密码、API Key）
  • 需要手动解决 git 冲突

现在自动进入 Phase 02: review ...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

此后不得在 Phase 02~10 中主动询问用户意见或等待用户确认，除非遇到上述例外情况。
