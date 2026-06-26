# Verify Checklist (Business Closure)

> 由 `phases/08b-verify.md` 加载。完整规则真源：`.claude/rules/verification-business-closure.md`。
> 来源：吸收 yx-flow `prompts/verify-checklist.md`。

## A. 审计演示路径

> 对应 `prompts/design-template.md §14 追溯与审计可演示`（§14.4 审计应答卡片 + §14.2/14.3 追溯链）。

- [ ] 设计文档 §14.4 每张"审计应答卡片"的演示路径已实际走通
- [ ] §14.2 向上追溯链 + §14.3 向下追溯链至少各 1 条可端到端走查
- [ ] 演示过程系统响应正确（创建/查询/状态变更等）
- [ ] 结果在 UI 可见，不依赖刷新
- [ ] 异常路径（权限不足、数据不存在、状态不允许）有友好提示
- [ ] 关键状态变更触发审计日志或事件通知

## B. 操作动线

- [ ] 用户从入口（通知/列表/搜索）→ 操作页 → 结果页 全程不断裂
- [ ] 引用其他实体时使用搜索选择器或跳转链接（不让用户记忆 ID）
- [ ] 确认/删除/审批等关键操作展示被操作对象的关键信息
- [ ] 列表 >3 条时有批量操作（批量删除/批量审批/批量导出）
- [ ] 操作成功后 UI 自动刷新（不靠用户手动 F5）

## C. 前后端对齐

- [ ] 后端 Service 新增方法都有前端入口（按钮/链接/快捷键）
- [ ] 后端新增配置项有前端管理页面可编辑（非配置文件硬编码）
- [ ] 权限三点一致：
  - `{{config.permissions.menu_table}}.{{config.permissions.perms_field}}` SQL 中的权限点
  - 后端 Controller `{{config.permissions.backend_annotation}}("xxx:yyy")`
  - 前端按钮 `{{config.permissions.frontend_directive}}="['xxx:yyy']"`
- [ ] 字段约束三点一致：
  - DB CHECK / NOT NULL / 长度 / 精度
  - Domain 字段类型（BigDecimal / Date / 长度注解）
  - 前端表单 rules（required / maxlength / precision）

## D. 数据闭环

- [ ] 设计文档中的"数据闭环验证 SQL"可执行
- [ ] 无孤立数据：
  - 主单取消时子单/Lot/Task 已联动取消或清理
  - 删除文档时关联的附件/版本/审批历史按需级联或保留
- [ ] 软删除字段（`del_flag` / `deleted`）在所有查询路径生效
- [ ] 唯一约束的 partial index 仅对未删除记录生效（`WHERE del_flag = 0`）

## E. 验证报告模板

```
## Phase 08b — Verify Report

| 类别 | 状态 | 备注 |
|------|------|------|
| A. 审计演示路径 | ✅ / ❌ | {断裂点 if any} |
| B. 操作动线 | ✅ / ❌ | {断裂点 if any} |
| C. 前后端对齐 | ✅ / ❌ | {不一致项 if any} |
| D. 数据闭环 | ✅ / ❌ | {孤立数据 if any} |

Verdict: passed / blocked
Next: /dev-flow:merge-verify | fix → re-run Phase 08b
```
