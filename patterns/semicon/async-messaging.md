# 异步消息 Pattern（事件驱动 + 幂等 + Outbox + 死信）

> 启用条件：`config.patterns_enabled` 含 `semicon/async-messaging`。
> 适用场景：封测高并发事件（设备采集/状态变更/良率更新）的可靠异步处理。

## 适用场景

- SECS/GEM 事件采集后异步触发 SPC/良率计算（不阻塞采集）
- Lot 状态变更广播给订阅方（WMS/排程/大屏）
- 跨服务事件（测试结果 → 良率服务 → 报表服务）

## 编号步骤

1. **幂等键**：每个事件含业务幂等键（如 `equipment_id:rptid:ts`），消费者落 `processed_event` 表，重复消费直接丢弃
2. **Outbox 模式**（事务一致性）：业务事务内同事务写 outbox 表，独立轮询/CDC 发到 MQ，避免"业务成功但消息丢了"
   ```sql
   -- 业务事务内
   INSERT INTO lot (...) VALUES (...);
   INSERT INTO outbox (aggregate_id, event_type, payload) VALUES (:lot_id, 'LOT_HOLD', :json);
   -- COMMIT
   -- 独立进程：SELECT ... FROM outbox WHERE sent=false → 发 MQ → 标 sent=true
   ```
3. **至少一次 + 幂等**：MQ 保证至少一次投递（可能重复），消费者靠幂等键去重 → 等效 exactly-once
4. **死信处理**：消费失败重试 N 次（指数退避）后进死信队列（DLQ），人工介入 + 告警
5. **事件版本化**：payload 含 `schema_version`，消费者按版本路由处理，允许渐进升级
6. **顺序保证**：同一 aggregate_id（如同 Lot）的事件路由到同一分区，保证顺序；跨 Lot 不要求顺序

## 伪代码（Outbox + 幂等消费）

```java
// 生产端（业务事务内）
@Transactional
public void holdLot(Long lotId, String reason) {
    Lot lot = lotRepo.findById(lotId).get();
    lot.hold(reason); lotRepo.save(lot);
    outboxRepo.save(new Outbox(lotId, "LOT_HOLD", toJson(lot)));  // 同事务
}

// 消费端（幂等）
@RabbitListener(queues = "lot.events")
public void onEvent(LotEvent evt) {
    if (processedRepo.existsByDedupKey(evt.dedupKey())) return;  // 幂等
    spcService.recalc(evt.lotId);
    yieldService.recalc(evt.lotId);
    processedRepo.save(new Processed(evt.dedupKey()));
}
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 消息丢失 | 先发 MQ 再写 DB，DB 失败 | Outbox 同事务 |
| 重复消费副作用 | 无幂等 | 业务幂等键 + processed 表 |
| 死信淹没 | 无限重试 | N 次后 DLQ + 告警 |
| 乱序导致状态错 | 同 Lot 事件跨分区 | 按 aggregate_id 分区 |
| 升级断裂 | payload 无版本 | schema_version 字段 |

## 关联

- 设备事件源见 `patterns/semicon/secs-gem.md`
- 状态变更见 `patterns/semicon/lot-state-machine.md`
- 审计要求见 `patterns/semicon/data-integrity.md`
