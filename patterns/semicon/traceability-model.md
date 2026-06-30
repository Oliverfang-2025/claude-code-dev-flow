---
id: semicon/traceability-model
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/traceability-model
external_authority_required: true
---

# 追溯模型 Pattern（die↔wafer↔lot↔工序↔设备↔Recipe 血缘）

> 启用条件：`config.patterns_enabled` 含 `semicon/traceability-model` 且 `config.complexity_factors.involves_lot_traceability == true`。
> 适用场景：任一 die 可向上追溯到 wafer/Lot/工序/设备/Recipe/操作员/SPC 状态，向下追溯到下游工序/客户。

## 适用场景

- 客户投诉/退货（RMA）：给一个 die/bin → 反查全部生产履历
- 质量异常溯源：SPC 失控 → 找同时段同设备所有 Lot
- 合规审计：FDA/JEDEC 要求的"任一产品可完整追溯"

## 血缘层级

```
die (最小追溯单元)
 └─ wafer (晶圆)
     └─ lot (批次，可能经 Split/Merge 有父子，见 lot-state-machine.md)
         └─ process_event (工序事件，design-template §4.5)
             ├─ equipment (设备)
             ├─ recipe_version (Recipe 版本)
             ├─ operator (操作员)
             └─ param_measurement (参数快照)
```

## 编号步骤

1. **外键完整性**：每层必须强外键（非软关联），追溯查询靠 JOIN 不靠字符串匹配
2. **向上追溯查询**（die → 全履历）：
   ```sql
   -- 给 die_id，反查全部生产履历
   SELECT pe.operation_seq, pe.equipment_id, pe.recipe_id, pe.operator_id,
          pe.param_snapshot, pe.occurred_at, e.status AS eq_status
   FROM die d
   JOIN wafer w ON d.wafer_id = w.wafer_id
   JOIN lot l ON w.lot_id = l.lot_id
   JOIN process_event pe ON pe.lot_id = l.lot_id
   JOIN equipment e ON pe.equipment_id = e.equipment_id
   WHERE d.die_id = :die_id
   ORDER BY pe.occurred_at;
   ```
3. **向下追溯查询**（Lot/设备 → 受影响 die）：
   ```sql
   -- 给设备+时段，反查所有 die（SPC 失控/设备告警时用）
   SELECT d.die_id, w.wafer_id, l.lot_id, d.bin
   FROM process_event pe
   JOIN lot l ON pe.lot_id = l.lot_id
   JOIN wafer w ON w.lot_id = l.lineage_root_id  -- 含 Split 子 Lot
   JOIN die d ON d.wafer_id = w.wafer_id
   WHERE pe.equipment_id = :eq_id
     AND pe.occurred_at BETWEEN :t1 AND :t2;
   ```
4. **血缘树遍历**（Split/Merge 产生的多代父子）：用递归 CTE 遍历 `parent_lot_id`：
   ```sql
   WITH RECURSIVE lineage AS (
     SELECT lot_id, parent_lot_id, 0 AS depth FROM lot WHERE lot_id = :lot_id
     UNION ALL
     SELECT l.lot_id, l.parent_lot_id, lv.depth+1
     FROM lot l JOIN lineage lv ON l.parent_lot_id = lv.lot_id
   )
   SELECT * FROM lineage;  -- 整棵血缘树
   ```
5. **追溯性能**：process_event 上 BRIN 索引（时序）+ (lot_id, operation_seq) B-Tree；die 量大时考虑分表/列存
6. **审计可演示**：design-template §14.4 审计应答卡片必须含至少 1 条向上 + 1 条向下追溯链的可执行 SQL

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 软关联断链 | die 用 wafer_sn 字符串而非外键 | 强外键 + 级联 |
| Split 子 Lot 漏追溯 | 只查直系 lot_id | 递归 CTE 遍历血缘树 |
| 参数快照丢失 | 只存参数 ID 不存值 | param_snapshot JSONB 存当时值（Recipe 改了也能还原） |
| 大表 JOIN 慢 | die 千万级全扫 | 时段/设备预过滤 + 索引 |
| 追溯链不完整 | 某层外键可空 | 关键层 NOT NULL（设备/Recipe/操作员） |

## 关联

- schema 见 design-template §4.5（process_event / param_measurement）
- 血缘字段见 §2.5b
- 审计演示见 §14.4
- 合规要求见 `patterns/semicon/data-integrity.md`
