---
name: dev-flow:verify
description: "业务闭环验证（审计/动线/对齐/数据）。Triggers: '/dev-flow:verify', '验证', '业务验证'. Merge: superpowers:verification-before-completion v5.1.0 + dev-flow phase 08b."
version: "2.0.0"
---

# Verify: 业务闭环验证

> 合并自 superpowers:verification-before-completion v5.1.0 + dev-flow phase 08b

## 前置检查

- 验证 flow-state 中 Phase 08 (e2e) = completed，P0 用例全部通过
- 前置不满足 → 提示先做 e2e

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## Part I: Verification Before Completion（来自 superpowers）

### 验证原则

在标记任何工作完成之前，独立确认产出物符合预期：

1. **不看报告，看实际**：不信任"已完成"的声明，验证实际状态
2. **端到端验证**：不只是单元级别，验证完整用户路径
3. **边界条件**：测试边界和异常，不只是 happy path
4. **不跳过**：发现问题时必须修复，不推迟

### 验证清单

- [ ] 产出物存在且非空
- [ ] 核心功能路径可执行
- [ ] 错误处理正确
- [ ] 无遗留 TODO / placeholder
- [ ] 与设计文档一致

## Part II: Dev-Flow 业务闭环验证（dev-flow 增量）

### 执行步骤

Read `phases/08b-verify.md`，按指令执行：

1. **加载验证清单** — Read `prompts/verify-checklist.md`
2. **A. 审计演示路径验证** — 操作→响应→结果可见
3. **B. 操作动线验证** — 全程不断裂
4. **C. 前后端对齐验证** — Service 方法有前端入口
5. **D. 数据闭环验证** — 跑设计文档中的验证 SQL
6. **输出验证报告** — 写入 flow-state
7. **Update Flow State** — Phase 08b → completed
8. **Capture Learning** — 记录验证经验

### 预设路由

| Preset | 是否跑本 Phase |
|--------|--------------|
| quick | ❌ 跳过 |
| standard | ✅ 必跑 |
| full | ✅ 必跑 |

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:merge-verify`
