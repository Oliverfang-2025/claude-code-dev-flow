# 事务 Pattern（长流程批次事务 + Saga 补偿 + 分布式锁）

> 启用条件：`config.patterns_enabled` 含 `semicon/transaction`。
> 适用场景：封测跨多步骤业务流程（如"出货"涉及库存扣减/Lot 终态/发票/物流）的事务一致性。

## 适用场景

- 跨多个聚合/服务的长流程（无法用单 DB 事务包裹）
- Split/Merge/Ship 等需多表原子更新 + 外部系统调用
- 多操作员并发操作同一 Lot（并发控制）

## 编号步骤

1. **短事务优先**：能用单库事务就别 Saga（Split 内部 = 单事务；跨服务 Ship = Saga）
2. **Saga 补偿模式**：长流程拆成有序本地事务，每步定义补偿动作，任一步失败反向执行已成功的补偿
   ```
   ShipLot 流程：
   Step1: lot.status=Ship     补偿: lot.status=Running
   Step2: wms 扣库存          补偿: wms 加回库存
   Step3: 生成发票            补偿: 作废发票
   Step4: 通知物流            补偿: 取消物流单
   -- Step3 失败 → 反向跑 Step2 补偿 → Step1 补偿
   ```
3. **状态机 CAS**（并发控制，见 lot-state-machine.md Step 1）：UPDATE 带 version 条件，影响 0 行 = 并发冲突
4. **分布式锁**（必要时）：Redis/ZK 锁 Lot ID，防多操作员同时 Split；锁有 TTL + 持有者校验，防死锁
5. **幂等外部调用**：外部系统（WMS/物流）调用带请求 ID，重试不产生副作用
6. **流程状态持久化**：Saga 进度落 `saga_instance` 表（当前步/状态/补偿点），崩溃可恢复继续

## 伪代码（Saga 编排）

```java
public void shipLot(Long lotId) {
    Saga saga = sagaRepo.start("SHIP_LOT", lotId);
    try {
        execStep(saga, 1, () -> lotSvc.markShip(lotId),     () -> lotSvc.unmarkShip(lotId));
        execStep(saga, 2, () -> wms.deduct(lotId),           () -> wms.restore(lotId));
        execStep(saga, 3, () -> invoiceSvc.create(lotId),    () -> invoiceSvc.void(lotId));
        execStep(saga, 4, () -> logistics.notify(lotId),     () -> logistics.cancel(lotId));
        sagaRepo.complete(saga);
    } catch (Exception e) {
        sagaRepo.compensating(saga);  // 触发反向补偿
        throw e;
    }
}
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 补偿也失败 | Saga 半死状态 | 补偿失败 → DLQ + 人工 + 告警 |
| 锁泄漏 | 持锁进程崩溃 | TTL + 持有者校验 |
| 重复执行副作用 | 重试无幂等 | 请求 ID 幂等 |
| 长事务锁表 | 单大事务跨多表 | 拆 Saga 小事务 |
| 并发 Split | 无 CAS | version CAS 校验 |

## 关联

- 状态机 CAS 见 `patterns/semicon/lot-state-machine.md`
- 异步事件见 `patterns/semicon/async-messaging.md`
