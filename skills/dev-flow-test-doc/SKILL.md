---
name: dev-flow:test-doc
description: "设计文档→测试用例+幂等数据SQL。Triggers: '/dev-flow:test-doc', '写测试文档', 'test doc'. Merge: dev-flow phase 03 + testing methodology."
version: "3.1.0"
phase_index_ref: "phases/_index.yaml#03"
---

# Test-Doc: 测试文档

> 合并自 dev-flow phase 03 + E2E 测试方法论（P0/P1/P2 + 四要素判定）

## 前置检查

- 验证 flow-state 中 Phase 02 (review) = completed
- quick 通道跳过本阶段
- 前置不满足 → 提示先做 review / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

---

## Part I: 测试方法论（权威定义）

> 以下模型为全流程共享定义。`dev-flow:e2e` 和其他阶段引用此定义。

### P0/P1/P2 分级模型

| 优先级 | 含义 | 覆盖要求 |
|--------|------|---------|
| **P0** | 核心业务流程，失败 = 不可发布 | 必须 100% 覆盖 |
| **P1** | 重要辅助流程 | 必须 100% 覆盖 |
| **P2** | 边界条件、异常处理 | 建议覆盖 |

**分级判定规则：**

| 级别 | 定义 | 划入条件 |
|------|------|---------|
| P0 | 主业务链关键节点 | 核心业务 CRUD、状态流转关键节点、跨模块依赖链 |
| P1 | 重要支撑能力 | 版本配置、模板配置、非主链关键校验、权限控制 |
| P2 | 可用性与边界 | 页面可访问性、UI 控件可见性、异常输入处理、边界值 |

### 四要素 OK 判定模型

每个测试用例为 OK 必须同时满足四个要素：

1. **Action OK**：关键动作成功（新增/保存/提交/确认）
2. **State OK**：状态流转符合预期（如 DRAFT -> SUBMITTED -> CONFIRMED）
3. **Data OK**：关键业务键可回查命中（编码、单号、版本号等）
4. **Evidence OK**：保留证据（日志、截图、产出字段）

```text
判定算法：
FOR each TC:
  Evaluate Action/State/Data/Evidence
  if all true -> TC=PASS
  else -> TC=FAIL (record failed dimensions)

After all TC:
  p0PassRate = passedP0 / totalP0
  if p0PassRate < 1.0 -> result=FAIL
  else if key data chain incomplete -> result=FAIL
  else -> result=PASS
```

### 通用测试原则

1. **测用户行为，不测实现** — 以用户操作视角设计测试，不测内部 API 结构
2. **每条用例独立** — 不依赖其他用例的执行结果，可单独运行
3. **幂等数据** — 测试数据可重复创建，不与已有数据冲突

> `dev-flow:e2e` 在执行层补充两条原则：真实操作（Playwright 真实浏览器）和 condition-based waiting。

### 全流程 OK 判定

1. P0 用例 100% 通过（阻断级用例不可降级）
2. 关键数据链完整可追溯
3. 执行质量达标：无 404、无未处理错误弹框、无 error toast
4. 最终数据产物落盘

### 用例分级判定

| 级别 | 定义 | 失败影响 |
|------|------|---------|
| **P0 阻断** | 主业务链关键节点 | 任一失败即全流程 FAIL |
| **P1 重要** | 支撑能力 | 允许失败但需记录风险，且不得破坏数据链 |
| **P2 可用性** | 页面可访问与核心控件可见 | 允许 warning，不阻断主链 |

---

## Part II: 执行步骤

Read `{skill_base}/phases/03-test-doc.md`，按指令执行：

1. **Load Design Document** — Read design-doc
2. **Load Test Template** — Read `{skill_base}/prompts/test-doc-template.md`
3. **Generate Test Cases** — 基于设计文档生成测试用例
   - P0: 核心业务流程（100% 覆盖）
   - P1: 重要辅助流程（100% 覆盖）
   - P2: 边界条件、异常处理
   - 每个 TC 必须标注四要素验收标准（Action/State/Data/Evidence）
4. **Generate Idempotent Data SQL** — 测试数据可重复创建的 SQL 脚本
5. **Gate Verification** — 测试用例覆盖所有需求 / SQL 可执行
6. **Update Flow State** — Phase 03 → completed
7. **Capture Learning** — 记录测试文档阶段经验

### 使用模板

- `prompts/test-doc-template.md` — 测试文档模板

### 完成动作

Read `{skill_base}/phases/_common.md §update-flow-state`
Read `{skill_base}/phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:plan`
