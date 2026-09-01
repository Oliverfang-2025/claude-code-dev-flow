# Phase 10 — Business Closure Verify

> Trigger: `/dev-flow:verify` or automatic after `/dev-flow:e2e` completes (standard / full preset).
> 来源：吸收 yx-flow verify 阶段，作为 dev-flow 的业务闭环验证环节。

## Required Reading

执行本 phase 前必须先 Read 项目级真源（避免内嵌弱版规则）：

1. `{{config.project_rules.business_closure}}` — 业务闭环验证完整定义（审计路径 + 操作动线 + 前后端对齐 + 数据闭环）；如未配置则 Read `{skill_base}/references/governance/verification-business-closure.md`
2. `{{config.project_rules.compliance_ux_gate}}` — 合规与操作闭环 Gate（§14.4 审计应答卡片要求）；如未配置则 Read `{skill_base}/references/governance/design-compliance-ux-gate.md`
3. `{{config.project_rules.e2e_validation}}` — 真实数据验证守则（多角色矩阵 + No-bypass 原则）；如未配置则 Read `{skill_base}/references/governance/e2e-real-data-validation.md`

> **缺失处理**：rule 未配置且 `.claude/rules/` 文件不存在时，WARN 并降级 Read `{skill_base}/references/governance/{同名}.md` fallback（不静默跳过）。详见 `phases/_common.md §required-reading`。

## Objective

业务闭环验证：在 E2E（Phase 09）通过后、提交（Phase 11）之前，独立确认本次变更的**业务可用性闭环**已成立——审计员能演示、用户能跑完动线、配置能落地、数据能流转。

## Pre-conditions

- Phase 09（e2e）已完成，P0 用例全部通过
- 设计文档（`PLAN/...-design.md`）含 §14 追溯与审计可演示（来自 `prompts/design-template.md`，含 §14.4 审计应答卡片 / §14.5 操作动线 / §14.6 数据闭环验证 SQL）；如设计文档标注 §14 为 `N/A`，需确认判断依据后再跳过本 phase 的审计走查

## Step-by-Step Instructions

### Step 0: Load Learning Context

Read `.dev-flow/learnings.md`，提取本 phase 历史踩坑经验作为额外上下文。

> Gates 接线：业务闭环走查前，若项目启用 gates（config `gates.verify_change: true`），先跑 `node {skill_base}/scripts/gates/verify-change.cjs --profile delivery`，FAIL 项纳入本 phase 整改清单。

### Step 1: 加载验证清单

Read `prompts/verify-checklist.md`，按其中的清单逐项核对。

### Step 2: A. 审计演示路径验证

如设计文档含 §14 追溯与审计可演示章节（非 N/A），逐条按 §14.4 审计应答卡片走查：

- [ ] 操作 → 系统响应 → 结果可见，不依赖手动刷新
- [ ] 异常路径触发拦截/卡点时，提示信息面向业务人员可理解
- [ ] 状态变更触发审计日志（启用的 `patterns/<domain>/gates.md` 要求时强制；通用项目如适用）

### Step 3: B. 操作动线验证

如本次变更涉及前端页面，按 verification-business-closure.md §B 检查：

- [ ] 通知 → 打开页面 → 执行操作 → 看到结果，全程不断裂
- [ ] 引用其他实体不靠手输 ID（用搜索选择器或跳转链接）
- [ ] 确认类操作展示了被确认对象的关键信息
- [ ] 批量场景（>3 条）有批量操作入口

### Step 4: C. 前后端对齐验证

按 verification-business-closure.md §C 检查：

- [ ] 新增的后端 Service 方法都有前端操作入口
- [ ] 新增配置项暴露为管理页面可编辑字段（非藏代码）
- [ ] 权限三点一致（菜单 SQL = `{{config.permissions.backend_annotation}}` = `{{config.permissions.frontend_directive}}`）

### Step 5: D. 数据闭环验证

跑设计文档中的"数据闭环验证 SQL"：

- [ ] SQL 可执行
- [ ] 无孤立数据（如取消主单未清理子单）
- [ ] 删除有级联清理（或软删除标志位生效）

### Step 6: 输出验证报告

写入 flow-state 的 Phase 10 节：

```
### Phase 10: Verify
- Audit demo path: ✅ / ❌（具体断裂点）
- User journey: ✅ / ❌
- Backend↔Frontend alignment: ✅ / ❌
- Data closure: ✅ / ❌
- Verdict: passed / blocked
```

### Step 7: 不通过时

- 标记具体断裂点
- **禁止**跳过（"后面再补前端"违反 No-bypass 原则）
- 修复后重新跑本 phase
- 修复成本 >> 当前任务范围 → 走 No-bypass 的兜底（向用户提问：Claude Code: AskUserQuestion；其他: 直接输出等待回复）

### Step 8: Update Flow State

- Phase 10 status: `completed`
- 记录验证结论

### Step 9: Prompt User

```
业务闭环验证通过，建议下一步: /dev-flow:commit
```

### Step 10: Capture Learning

Record to flow-state's learning section:
- 哪些断裂点被发现（按 A/B/C/D 分类）
- 修复方式
- 是否触发 No-bypass 兜底（AskUserQuestion 或直接提问）

## Gate Conditions

- 4 类验证（审计演示路径 / 操作动线 / 前后端对齐 / 数据闭环）全部 ✅
- 不允许"后面再补"——必须当 phase 闭环
- 触发 No-bypass 兜底时，已有用户授权记录在 flow-state

## Preset Routing

| Preset | 是否跑本 Phase |
|--------|--------------|
| quick (S 级) | ❌ 跳过（S 级一般无前端页面/审计需求） |
| standard (M 级) | ✅ 必跑 |
| full (L 级) | ✅ 必跑 |

