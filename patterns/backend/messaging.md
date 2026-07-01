---
id: backend/messaging
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - backend/messaging
external_authority_required: false
---

# Messaging Pattern（Outbox + 重试 + 死信 + 顺序）

> 启用条件：系统存在异步事件、MQ、Webhook、定时投递、跨服务通知或前端实时推送。
> 目标：业务事务成功后消息一定可投递，消费者重复执行不产生副作用，失败可追踪可恢复。

## 适用场景

- 业务状态变更后发布领域事件
- 跨服务异步通知、报表刷新、搜索索引更新
- Webhook / MQ / CDC 投递
- 实时看板、告警、通知流

## 编号步骤

1. **事件命名**：使用 `{aggregate}.{action}.v{schema}`，例如 `order.paid.v1`；payload 必须含 `event_id`、`aggregate_id`、`occurred_at`、`schema_version`。
2. **Outbox 同事务**：业务表更新与 `outbox_event` 写入在同一个数据库事务内完成；禁止业务提交前直接发 MQ。
3. **投递进程**：独立 worker 或 CDC 读取未投递 outbox，发送成功后标记 `sent_at`；失败记录 `retry_count` 和 `last_error`。
4. **至少一次投递**：默认按 at-least-once 设计；消费者必须幂等，不能依赖 MQ 实现 exactly-once。
5. **死信队列**：超过 N 次重试进入 DLQ，记录原 payload、错误、下一步处理人；DLQ 必须有告警和回放入口。
6. **顺序保证**：同一 `aggregate_id` 路由到同一分区；跨聚合不承诺全局顺序。
7. **版本兼容**：新增字段向后兼容；破坏性 payload 变更必须新建 schema version。

## 参考表结构

```sql
CREATE TABLE outbox_event (
  event_id        VARCHAR(64) PRIMARY KEY,
  aggregate_type  VARCHAR(64) NOT NULL,
  aggregate_id    VARCHAR(128) NOT NULL,
  event_type      VARCHAR(128) NOT NULL,
  schema_version  INT NOT NULL,
  payload_json    TEXT NOT NULL,
  created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  sent_at         TIMESTAMP NULL,
  retry_count     INT NOT NULL DEFAULT 0,
  last_error      TEXT NULL
);
```

## 验收门

| 检查项 | 通过标准 |
|--------|----------|
| 事务一致性 | 业务更新和 outbox 写入同事务 |
| 重试可控 | 有最大重试次数、退避策略和 DLQ |
| 消费幂等 | 消费者以业务幂等键去重 |
| 版本兼容 | payload 含 schema_version |
| 顺序范围明确 | 文档写明按哪个 key 保序 |

## 关键陷阱

| 陷阱 | 后果 | 修复 |
|------|------|------|
| 先发 MQ 再提交 DB | 消息发出但业务回滚 | Outbox 同事务 |
| 只靠 MQ 去重 | 重启/重投后副作用重复 | 消费端幂等表或业务唯一键 |
| 无限重试 | 队列拥塞、告警淹没 | N 次后 DLQ + 人工回放 |
| payload 无版本 | 消费者升级断裂 | schema_version + 兼容解析 |

## 关联

- 幂等细则见 `patterns/backend/idempotency.md`
- 长流程补偿见 `patterns/backend/distributed-tx.md`
