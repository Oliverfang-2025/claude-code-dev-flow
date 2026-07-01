---
id: semicon/secs-gem
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/secs-gem
external_authority_required: true
---

# SECS/GEM 设备联机 Pattern

> 启用条件：`config.patterns_enabled` 含 `semicon/secs-gem` 且 `config.complexity_factors.involves_device_integration == true`。
> 适用场景：封测设备（探针台/测试机/分选机/贴片机）通过 HSMS 联机，采集事件 + 远程控制。

## 适用场景

- CP/FT 测试设备实时上报测试结果（S6F11 Event Report）
- 远程下发控制命令（S2F1 Command Send / RCS）
- 设备告警联动 Hold（S5F1 Alarm Send）
- 设备状态轮询（S1F1 Are You There / S1F2）

## Stream/Function 路由表

| Stream.Function | 名 | 方向(Host↔Equip) | 用途 | 处理 |
|----------------|-----|------------------|------|------|
| S1F1/F2 | Are You There / On Line | H→E / E→H | 心跳/上线 | 应答 + 标记 online |
| S1F13/F14 | Establish Comm | 双向 | 建链握手 | Select 完成后发 |
| S2F1/F2 | Command Send / Ack | H→E | 远程命令 RCS | 设备执行后回结果 |
| S2F17/F18 | Date/Time | H→E | 时钟同步 | 防止设备时钟漂移 |
| S5F1/F2 | Alarm Send / Ack | E→H | 告警 | 落库 + 联动 Hold |
| S6F11/F12 | Event Report / Ack | E→H | 事件采集 | 去重 + 落库 |
| S7F1/F2 | Process Job Load | H→E | 下发生产工单 | 设备开始加工 |

## 编号步骤

1. **建连生命周期**：设备上电 → HSMS Select（TCP 层）→ S1F13 Establish Comm → 心跳 S1F1 每 30s
2. **事件去重**：S6F11 每条含 `CEID + RPTID + 时间戳`，用 `(equipment_id, rptid, ts)` 做幂等键，重复上报直接丢弃（设备重发是常态）
3. **远程命令下发 RCS**：S2F1 含 `RCMD + CPNAME/CPVAL`，必须等 S2F2 Ack 才算成功；超时（默认 10s）重试 ≤3 次后标记设备 unresponsive
4. **告警联动**：S5F1 ALCD=Fatal（ALCD 位 7=1）→ 自动 Hold 相关 Lot（写 lot_status=Hold + 记审计）
5. **断连缓冲**：连接断开时缓冲未确认事件，重连后按时间序补传；补传事件标 `replayed=true` 不触发二次 Hold

## 伪代码（Java/Spring）

```java
@SecsMessage(stream=6, function=11)
public void onEventReport(S6F11 msg) {
    String dedupKey = msg.equipmentId + ":" + msg.rptId + ":" + msg.ts;
    if (eventRepo.existsByDedupKey(dedupKey)) return;  // 幂等去重
    ProcessEvent evt = mapToProcessEvent(msg);
    eventRepo.save(evt);
    // 异步触发 SPC 计算 + 良率更新
    eventBus.publish(new EventCollectedEvent(evt));
}

public CommandAck sendRemoteCommand(Long eqId, int rcmd, Map<String,Object> params) {
    S2F1 cmd = S2F1.builder().rcmd(rcmd).params(params).build();
    CompletableFuture<S2F2> fut = secsSession.send(eqId, cmd);
    S2F2 ack = fut.get(10, TimeUnit.SECONDS);  // 超时 10s
    return CommandAck.from(ack);
}
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 事件重复落库 | 设备重发 S6F11 | 幂等键去重（equipment_id+rptid+ts） |
| 命令假成功 | 只发不等 Ack | 必须等 S2F2 或超时 |
| 时钟漂移导致事件乱序 | 未同步时钟 | 定期 S2F17 同步 |
| 断连丢事件 | 无缓冲 | 重连补传 + replayed 标记 |
| 告警未联动 Hold | 只记录不动作 | ALCD=Fatal 自动 Hold |

## 关联

- 数据落库 schema 见 design-template §4.5
- 异步事件处理见 `patterns/semicon/async-messaging.md`
- 设备状态审计见 `patterns/semicon/data-integrity.md`
