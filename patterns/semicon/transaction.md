---
id: semicon/transaction
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/transaction
external_authority_required: true
---

# 封测事务 Pattern（Lot Split/Merge/Ship 行业示例）

> 启用条件：`config.patterns_enabled` 含 `semicon/transaction`。
> 通用本地事务、CAS、Saga、补偿、分布式锁见 `patterns/backend/transaction.md` 与 `patterns/backend/distributed-tx.md`；本文件只保留封测业务流程示例。

## 行业流程边界

| 流程 | 推荐一致性模型 | 行业注意点 |
|------|----------------|------------|
| Lot Split | 单库短事务 + status/version CAS | 子 Lot 数量、wafer 范围、父 Lot 状态必须同事务一致 |
| Lot Merge | 单库短事务 + 锁顺序 | 多 Lot 合并按 lot_id 排序加锁，避免死锁 |
| Lot Hold/Release | 状态 CAS + 审计 | Hold 原因、责任人、Release 复核必须可追溯 |
| Ship Lot | Saga | Lot 终态、WMS、发票、物流可能跨系统 |
| Scrap | 双签 + 不可逆状态 | 需电子签名和审计留痕 |

## Ship Lot Saga 示例

```text
Step1: lot.status = SHIPPED       补偿: lot.status = PACKED
Step2: WMS 扣库存                 补偿: WMS 加回库存
Step3: 生成发票/装箱单             补偿: 作废单据
Step4: 通知物流/客户门户           补偿: 取消物流通知或发更正事件
```

行业门槛：
- 每步携带 `lot_id`、`customer_id`、`request_id`，外部系统按 request_id 幂等。
- 补偿不允许跨客户访问数据。
- 补偿失败进入人工队列，记录对客户交付的影响。

## Lot Split CAS 示例

```sql
UPDATE lot
SET status = 'SPLIT', version = version + 1
WHERE lot_id = :parent_lot_id
  AND status IN ('RUNNING', 'HOLD')
  AND version = :expected_version;
```

影响行数为 0 时，必须提示 Lot 状态已变化并重新读取，不得继续创建子 Lot。

## 关联

- 通用事务：`patterns/backend/transaction.md`
- 通用 Saga：`patterns/backend/distributed-tx.md`
- Lot 状态机：`patterns/semicon/lot-state-machine.md`
- 数据完整性：`patterns/semicon/data-integrity.md`
