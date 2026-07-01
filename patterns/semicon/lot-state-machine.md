---
id: semicon/lot-state-machine
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/lot-state-machine
external_authority_required: true
---

# Lot 状态机 Pattern（Split/Merge/Rework/Hold/Scrap）

> 启用条件：`config.patterns_enabled` 含 `semicon/lot-state-machine` 且 `config.complexity_factors.has_state_machine == true`。
> 适用场景：封测批次（Lot）全生命周期状态流转，含 Split/Merge/Rework 等数量守恒操作。

## 适用场景

- Lot/Wafer/Die 三层状态机（见 design-template §2.5a）
- Split（拆批）/Merge（合批）/Rework（返工）/Hold（暂停）/Scrap（报废）
- 父子血缘维护（见 design-template §2.5b）

## Lot 状态集

| 状态 | 含义 | 合法后继 |
|------|------|---------|
| Released | 已下发未投产 | Running |
| Running | 加工中 | Hold / Complete-Op / Scrap |
| Hold | 暂停（质量/设备/人工） | Running / Scrap |
| Complete-Op | 当前工序完成 | Running(下一 op) / Ship / Scrap |
| Rework | 返工中（回流到指定 op） | Running |
| Split-Src | 拆批源（瞬态） | Running |
| Merge-Dst | 合批目标（瞬态） | Running |
| Ship | 已出货（终态） | （无） |
| Scrap | 已报废（终态） | （无） |

> **非法转移阻断**：如 Ship→Running、Scrap→任何。用状态机表（白名单）校验，不允许 else 放行。

## 数量守恒铁律

任一操作必须满足（见 design-template §2.5b 公式）：

```
Σ(输入) = Σ(输出) + Σ(Scrap)
```

| 操作 | 校验 | 失败处理 |
|------|------|---------|
| Split | parent.qty == Σ(child.qty) | 阻断 + 审计 |
| Merge | Σ(src.qty) == dst.qty | 阻断 + 审计 |
| Rework | qty 不变（只改状态/op_seq） | 阻断 |
| Scrap | scrap.qty <= lot.qty | 阻断 |

## 编号步骤

1. **状态转移 CAS**（Compare-And-Swap 防并发）：
   ```sql
   UPDATE lot SET status=:new, version=version+1
   WHERE lot_id=:id AND status=:expected AND version=:v;
   -- 影响行数=0 → 状态已变（并发），重读后重试或报错
   ```
2. **Split 原子化**：单事务内（建子 Lot + 扣减父 Lot + 写血缘 + 数量校验），任一步失败全回滚
3. **Merge 审批**：同血缘 Merge 自动；**跨血缘 Merge 必须人工审批**（写 approval 表 + 审计）
4. **Rework 回流点**：`rework_from_op` 字段记录回流源工序，回流时 op_seq 重置到该点，血缘链保留（可追溯到返工原因）
5. **Hold 联动**：SPC 失控（见 spc-control-chart.md）/ 设备告警（见 secs-gem.md S5F1 Fatal）/ 人工 → 自动 Hold 相关 Lot
6. **状态变更全审计**：每次 status 变更写 audit_log（操作人/前后值/原因码），满足 data-integrity.md ALCOA+

## 伪代码（Split）

```java
@Transactional
public List<Lot> splitLot(Long parentId, List<Integer> childQtys) {
    Lot parent = lotRepo.findById(parentId).orElseThrow();
    int sum = childQtys.stream().mapToInt(i->i).sum();
    if (sum != parent.getQty()) throw new QtyImbalanceException(parent.getQty(), sum);

    List<Lot> children = new ArrayList<>();
    for (int q : childQtys) {
        Lot c = Lot.builder()
            .parentLotId(parentId).lineageRootId(parent.getLineageRootId())
            .qty(q).status(LotStatus.Running).build();
        children.add(lotRepo.save(c));
    }
    parent.setStatus(LotStatus.SplitSrc);  // 源标瞬态
    lotRepo.save(parent);
    auditLog.record(parentId, "SPLIT", parent.getQty()+"→"+childQtys, currentUser());
    return children;
}
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 并发重复 Split | 两个操作员同时 | CAS version 校验 |
| 数量漂移 | 浮点累加 | 用整数 qty（单位 die），禁 double |
| 跨血缘静默 Merge | 无审批 | 强制 approval 表 |
| Rework 丢追溯 | 删原 Lot 建新 Lot | 保留血缘链 + rework_from_op |
| 状态变更无审计 | 直接 UPDATE | 强制 audit_log |

## 关联

- 血缘字段定义见 design-template §2.5b
- 数量守恒 SQL 见 §14.6
- Saga 补偿（长流程）见 `patterns/semicon/transaction.md`
