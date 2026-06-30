---
id: backend/idempotency
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - backend/idempotency
external_authority_required: false
---

# Idempotency Pattern（请求幂等 + 消费去重）

> 启用条件：接口/消费者可能被重试、重复点击、MQ 重投、Webhook 重放或定时任务重复执行。
> 目标：同一业务意图执行多次，最终状态与执行一次一致。

## 幂等键来源

| 场景 | 推荐幂等键 |
|------|------------|
| HTTP 创建/提交 | `Idempotency-Key` header + 用户 ID |
| 业务状态流转 | `{aggregate_id}:{from_status}:{to_status}:{command_id}` |
| MQ 消费 | `event_id` 或 `{source}:{event_type}:{business_id}:{version}` |
| Webhook | 第三方事件 ID + 签名时间窗口 |
| 定时任务 | `{job_name}:{business_date}:{shard}` |
| 外部调用 | `request_id` / `Idempotency-Key` + 业务单号 |

## 编号步骤

1. **先定语义**：明确重复请求是返回首次结果、直接忽略，还是报“已处理”。
2. **幂等记录表**：保存 key、请求摘要、处理状态、响应摘要、过期时间。
3. **原子占位**：先 `INSERT` 幂等键，唯一冲突则读取已有结果；禁止先查再写。
4. **处理中状态**：`processing` 超时可恢复；避免第二个请求误以为失败后重复执行。
5. **副作用保护**：外部调用、扣库存、发消息前都要确认幂等记录状态。
6. **响应复用**：已完成请求返回同一业务结果，避免客户端因为重试看到不一致响应。
7. **清理策略**：按业务风险设置 TTL；财务/审计类保留更久。

## 外部调用幂等

| 场景 | 要求 |
|------|------|
| 调第三方创建/扣减/支付 | 请求必须携带幂等键或业务单号；本地记录请求摘要、第三方流水号和最终状态 |
| 调用超时结果未知 | 先查询第三方状态或对账，不要立即重复发起不可幂等请求 |
| 第三方无幂等能力 | 本地 outbox + 人工补偿；重试前必须确认对方未处理 |
| 回调与主动查询并存 | 以第三方事件 ID 或业务单号去重，状态流转使用 CAS |

外部调用的幂等记录必须能回答三件事：是否发起过、对方是否受理、最终业务状态是否已落本地。

## 参考表结构

```sql
CREATE TABLE idempotency_record (
  idem_key       VARCHAR(160) PRIMARY KEY,
  request_hash   VARCHAR(64) NOT NULL,
  status         VARCHAR(20) NOT NULL,
  response_json  TEXT NULL,
  created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  expires_at     TIMESTAMP NULL
);
```

## 验收门

| 检查项 | 通过标准 |
|--------|----------|
| 原子性 | 幂等键用唯一约束原子占位 |
| 请求一致 | 同 key 不同 payload 会拒绝 |
| 副作用安全 | 重试不会重复扣减/发放/通知 |
| 外部调用 | 超时未知结果有查询、对账或人工补偿路径 |
| 可恢复 | processing 超时有恢复或人工处理路径 |
| 可观测 | 重复命中、冲突、超时有日志/指标 |

## 关键陷阱

| 陷阱 | 后果 | 修复 |
|------|------|------|
| 幂等键只用时间戳 | 重复请求无法识别 | 使用业务意图 ID |
| 查后再写 | 并发穿透 | 唯一键 INSERT |
| key 相同 payload 不同 | 错把不同请求当重复 | 保存 request_hash 并比对 |
| 只保护入口 | 下游副作用仍重复 | 外部调用也带请求 ID |
