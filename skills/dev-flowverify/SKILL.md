---
name: dev-flow:verify
description: "业务闭环验证（审计/动线/对齐/数据）。Triggers: '/dev-flow:verify', '验证', '业务验证', 'verify'. Merge: superpowers:verification-before-completion v5.1.0 (实例化) + dev-flow phase 08b."
version: "2.0.2"
---

# Verify: 业务闭环验证

> 合并自 superpowers:verification-before-completion v5.1.0 (业务验证实例化版本) + dev-flow phase 08b

## 前置检查

- 验证 flow-state 中 Phase 08 (e2e) = completed
- **preset 感知**：full 预设下本阶段为必选 gate，不可跳过；standard 预设下为可选
- 前置不满足 → full: 阻断并提示先完成 e2e / standard: 提示跳过或继续

## 项目配置

Read `.dev-flow/config.md`，缓存 config。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

## Part I: 业务验证原则（来自 superpowers:verification-before-completion）

### Iron Law

```
没有运行验证命令就不能声称完成。
违反此规则的字面意义即违反其精神。
```

### 业务验证的 Gate Function

对每个验证项：

```
1. IDENTIFY: 什么命令/操作能证明这个业务闭环？
2. RUN: 执行完整验证（启动服务、操作 UI、检查数据）
3. READ: 完整输出，检查退出码
4. VERIFY: 输出是否确认了声称？
   - 如果否：用证据陈述实际状态
   - 如果是：用证据陈述声称
5. CLAIM: 只有确认后才能声明通过
```

跳过任何步骤 = 不是在验证。

### 业务验证特有的声称 vs 必要证据

| 声称 | 必须有 | 不够 |
|------|--------|------|
| 审计路径通 | 实际操作审计演示 + Playwright 截图 | "代码逻辑上是对的" |
| 用户动线不断裂 | Playwright 完整操作流程（从登录到目标功能） | "每个页面都看了" |
| 前后端对齐 | API 调用返回正确数据 + 前端正确展示 | "字段名一致" |
| 数据闭环 | SQL 查询确认无孤立数据 + CRUD 完整 | "CRUD 都写了" |

### 借口 vs 现实

| 借口 | 现实 |
|------|------|
| "逻辑上没问题" | 运行验证 |
| "之前测过了" | 重新跑，代码可能变了 |
| "这个很小不影响" | 每个闭环项独立判断 |
| "测试通过了" | 测试通过 ≠ 业务闭环验证通过 |
| "Lint 通过了" | Lint ≠ 业务正确性 |

## Part II: Dev-Flow 业务验证执行
> **与 e2e 的职责分界**：verify 不重新执行 Playwright 全链路测试。verify 复用 e2e 产物（报告 + chain-data + 截图/视频）做业务层面的闭环审查。如果确实需要补充验证点，应复用 e2e 的 spec 文件和 fixture，不重新编写。verify 的 Data Integrity Verification scope 为生产数据闭环验证（非 e2e 测试数据回收）。

### 执行步骤

Read `{skill_base}/phases/08b-verify.md`，按指令执行：

1. **Audit Trail Verification** — 审计演示路径可走通
2. **User Journey Verification** — 用户操作动线不断裂
3. **Frontend-Backend Alignment** — 新增后端能力有前端入口
4. **Data Integrity Verification** — 数据闭环 SQL 可执行且无孤立数据
5. **Gate Verification** — 按业务验证 Gate Function 逐项验证
6. **Update Flow State** — Phase 08b → completed
7. **Capture Learning** — 记录验证经验

### 使用模板

- `prompts/verify-checklist.md` — 业务验证清单模板

### 完成动作

Read `{skill_base}/phases/_common.md §update-flow-state`
Read `{skill_base}/phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:merge-verify`
