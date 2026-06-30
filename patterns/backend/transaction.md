---
id: backend/transaction
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - backend/transaction
external_authority_required: false
---

# Transaction Pattern（本地事务 + 隔离级别 + CAS）

> 启用条件：业务操作需要多表一致、状态流转、库存/额度/余额扣减或并发保护。
> 目标：用最小事务范围保护强一致数据，用显式并发控制处理冲突。

## 编号步骤

1. **事务边界**：事务只包数据库读写，不包远程 HTTP、MQ 发送、文件上传、用户等待。
2. **传播行为**：服务入口统一开启事务；内部方法不要随意 `REQUIRES_NEW`，除非审计/日志明确允许独立提交。
3. **隔离级别**：默认 Read Committed；余额/库存/排他状态需要行锁、唯一约束或 Serializable 兜底。
4. **状态 CAS**：状态流转用 `WHERE id=? AND status=? AND version=?`；影响 0 行即并发冲突。
5. **锁顺序**：多资源更新按稳定顺序加锁，避免死锁。
6. **事务后副作用**：事务提交后再发 MQ/通知；若必须可靠投递，使用 Outbox。
7. **异常语义**：业务可恢复错误返回明确状态；系统错误回滚并记录。

## CAS 示例

```sql
UPDATE work_order
SET status = 'APPROVED', version = version + 1, updated_at = CURRENT_TIMESTAMP
WHERE id = :id
  AND status = 'SUBMITTED'
  AND version = :version;
```

影响行数为 0 时，不要静默成功；返回并发冲突或重新读取最新状态。

## 验收门

| 检查项 | 通过标准 |
|--------|----------|
| 边界短 | 事务内没有远程调用/用户等待 |
| 状态安全 | 状态流转有 CAS 或锁 |
| 死锁预防 | 多资源锁顺序固定 |
| 副作用可靠 | 事务后发消息或 Outbox |
| 回滚明确 | 异常类型与回滚策略写清 |

## 关键陷阱

| 陷阱 | 后果 | 修复 |
|------|------|------|
| 事务过大 | 锁表/慢请求 | 拆小事务 |
| 先发消息再提交 | 消息与 DB 不一致 | 提交后发或 Outbox |
| 无版本字段 | 最后写覆盖 | version CAS |
| 查询后判断再更新 | 并发穿透 | 条件 UPDATE |
