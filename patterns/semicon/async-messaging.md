---
id: semicon/async-messaging
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/async-messaging
external_authority_required: true
---

# 封测异步消息 Pattern（SECS/GEM 事件 + Lot 事件）

> 启用条件：`config.patterns_enabled` 含 `semicon/async-messaging`。
> 通用可靠消息、Outbox、死信、顺序与幂等规则见 `patterns/backend/messaging.md` 和 `patterns/backend/idempotency.md`；本文件只描述封测行业事件语义。

## 行业事件源

| 事件源 | 典型事件 | aggregate_id | 保序要求 |
|--------|----------|--------------|----------|
| SECS/GEM | S6F11 Event Report、S5F1 Alarm | `equipment_id` | 同设备保序 |
| Lot 状态机 | TrackIn/TrackOut/Hold/Release/Scrap | `lot_id` | 同 Lot 保序 |
| STDF 解析 | Wafer/Lot 测试完成、Bin 汇总完成 | `lot_id` / `wafer_id` | 同 Lot 或 Wafer 保序 |
| SPC | 失控点、规则命中、处置完成 | `control_chart_id` | 同控制图保序 |

## 封测事件命名

| 事件 | payload 必填字段 | 订阅方 |
|------|------------------|--------|
| `equipment.event_report.v1` | equipment_id, ceid/rptid, event_time, raw_secs_message_id | 设备状态、SPC、追溯 |
| `equipment.alarm.v1` | equipment_id, alarm_code, severity, alarm_text, event_time | 告警、大屏、维修 |
| `lot.status_changed.v1` | lot_id, from_status, to_status, operation, operator_id | WMS、排程、大屏 |
| `test.bin_summary_ready.v1` | lot_id, wafer_id, pass_qty, fail_qty, bin_counts | 良率、报表、SPC |

## 行业门槛

1. **设备事件去重**：幂等键优先使用 `equipment_id:ceid:rptid:event_time`；设备时间不可信时追加 host receive timestamp。
2. **Lot 顺序**：同一 Lot 的 TrackIn/TrackOut/Hold/Release 事件必须进入同一分区，禁止跨分区乱序。
3. **原始报文留档**：SECS/GEM 原始报文 ID 必须能追溯到原始消息存储，不只保存加工后字段。
4. **SPC/良率异步**：设备采集链路不得同步等待 SPC/良率计算；计算失败走 DLQ 和告警。
5. **客户隔离**：跨客户订阅时 payload 不得泄露其他客户 Lot/Recipe/测试项。

## 关联

- 通用消息可靠性：`patterns/backend/messaging.md`
- 通用幂等：`patterns/backend/idempotency.md`
- 设备协议：`patterns/semicon/secs-gem.md`
- Lot 状态：`patterns/semicon/lot-state-machine.md`
