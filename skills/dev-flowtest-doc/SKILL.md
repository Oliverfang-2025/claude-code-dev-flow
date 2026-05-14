---
name: dev-flow:test-doc
description: "设计文档→测试用例+幂等数据SQL。Triggers: '/dev-flow:test-doc', '写测试文档', 'test doc'. Merge: dev-flow phase 03."
version: "2.0.0"
---

# Test-Doc: 测试文档

> 合并自 dev-flow phase 03

## 前置检查

- 验证 flow-state 中 Phase 02 (review) = completed
- quick 通道跳过本阶段
- 前置不满足 → 提示先做 review / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## 执行步骤

Read `phases/03-test-doc.md`，按指令执行：

1. **Load Design Document** — Read design-doc
2. **Load Test Template** — Read `prompts/test-doc-template.md`
3. **Generate Test Cases** — 基于设计文档生成测试用例
   - P0: 核心业务流程（100% 覆盖）
   - P1: 重要辅助流程（100% 覆盖）
   - P2: 边界条件、异常处理
4. **Generate Idempotent Data SQL** — 测试数据可重复创建的 SQL 脚本
5. **Gate Verification** — 测试用例覆盖所有需求 / SQL 可执行
6. **Update Flow State** — Phase 03 → completed
7. **Capture Learning** — 记录测试文档阶段经验

### 使用模板

- `prompts/test-doc-template.md` — 测试文档模板

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:plan`
