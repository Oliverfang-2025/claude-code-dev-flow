---
name: dev-flow:plan
description: "防幻觉核实 + 产出任务级实施计划。Triggers: '/dev-flow:plan', '做计划', 'plan', '实施计划'. Merge: superpowers:writing-plans v5.1.0 + dev-flow phase 04."
version: "2.0.0"
---

# Plan: 实施计划

> 合并自 superpowers:writing-plans v5.1.0 + dev-flow phase 04

## 前置检查

- 验证 flow-state 中 Phase 01 (design) = completed
- quick 通道允许跳过 Phase 02 (review) 和 Phase 03 (test-doc)
- standard/full 通道必须先完成 Phase 02 (review) 和 Phase 03 (test-doc)
- 前置不满足 → 提示先做缺失阶段 / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## Part I: Writing Plans（来自 superpowers:writing-plans）

### 计划文档规范

1. **粒度**：每个任务 2-5 分钟可完成
2. **文件结构**：先列出所有涉及的文件和职责
3. **无占位符**：每步必须有具体内容，禁止 TBD / TODO
4. **TDD**：写测试 → 跑测试 → 实现 → 跑测试 → 提交
5. **自审**：完成后对照 spec 检查覆盖度
6. **保存路径**：`PLAN/YYYYMMDD_NN_xxx-plan.md`

### 计划文档头部

每个计划必须包含：Goal、Architecture、Tech Stack。

### 任务结构

每个任务包含：Files（创建/修改/测试）、Steps（带复选框）、Commit 命令。

## Part II: Dev-Flow 防幻觉核实（dev-flow 增量）

### 执行步骤

Read `phases/04-plan.md`，按指令执行：

1. **Anti-Hallucination Verification** — Glob/Grep 验证所有文件路径
2. **Generate Implementation Plan** — 基于 writing-plans 规范产出任务清单
3. **Dev-Flow Gate Verification** — 文件路径已验证 / DDL 幂等 / 依赖顺序正确
4. **Update Flow State** — Phase 04 → completed
5. **Capture Learning** — 记录计划阶段经验

### 平台适配

无专有工具依赖。所有操作通过 Read/Glob/Grep/Bash 完成。

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:worktree`
