---
name: dev-flow:test-doc
description: "从设计文档生成测试用例 + 幂等测试数据SQL。Triggers: '/dev-flow:test-doc', '写测试文档', 'test doc'. Merge: dev-flow phase 03."
version: "2.0.0"
---

# Test-Doc: 测试文档生成

> dev-flow phase 03

## 前置检查

- 验证 flow-state 中 Phase 02 (review) = completed
- 前置不满足 → 提示先做 review / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## 执行步骤

Read `phases/03-test-doc.md`，按指令执行：

1. **Load Context** — 加载设计文档和 flow-state
2. **Generate Test Cases** — 从设计文档提取测试场景
3. **Generate Idempotent Test Data SQL** — 可重复执行的测试数据脚本
4. **Gate Verification** — 测试用例覆盖所有场景
5. **Update Flow State** — Phase 03 → completed
6. **Capture Learning** — 记录测试文档经验

### 使用模板

- `prompts/test-doc-template.md` — 测试文档模板

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:plan`
