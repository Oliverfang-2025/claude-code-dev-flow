---
id: db/soft-delete
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - db/soft-delete
external_authority_required: false
---

# Soft Delete Pattern（逻辑删除 + 局部唯一索引）

> 启用条件：业务记录删除后仍需审计、恢复、留档或避免历史引用断裂。
> 目标：删除可追踪、查询默认排除、唯一约束不被历史记录卡死。

## 标准字段

| 字段 | 类型建议 | 说明 |
|------|----------|------|
| del_flag / deleted | BOOLEAN/CHAR | 0=有效，1=删除 |
| deleted_by | VARCHAR/BIGINT | 删除人 |
| deleted_at | TIMESTAMP | 删除时间 |
| delete_reason | VARCHAR | 可选，关键业务必填 |

## 编号步骤

1. **默认查询过滤**：Repository/Mapper 默认追加 `deleted = false`，管理端历史查询显式打开。
2. **删除变更为 UPDATE**：禁止业务直接 `DELETE FROM`，改为设置删除字段。
3. **局部唯一索引**：唯一约束只约束未删除记录，避免历史记录阻塞重建。
4. **外键策略**：被引用记录禁止软删或进入“不可用”状态；不要让引用指向不可解释状态。
5. **恢复策略**：恢复前检查唯一键冲突和业务状态是否仍合法。
6. **清理策略**：物理归档/清理只在留档期后由治理任务执行。

## 索引示例

PostgreSQL：

```sql
CREATE UNIQUE INDEX uk_user_email_active
ON app_user(email)
WHERE deleted = false;
```

MySQL 可用组合唯一键：

```sql
CREATE UNIQUE INDEX uk_user_email_active
ON app_user(email, del_flag);
```

## 验收门

| 检查项 | 通过标准 |
|--------|----------|
| 删除可审计 | deleted_by/deleted_at 可追踪 |
| 查询默认安全 | 普通列表不显示已删除 |
| 唯一键可复用 | 未删除记录唯一，已删除记录不阻塞 |
| 恢复有校验 | 恢复前检查冲突 |
| 物理删受控 | 只由归档/留档任务执行 |
