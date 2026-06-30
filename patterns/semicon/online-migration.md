---
id: semicon/online-migration
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/online-migration
external_authority_required: true
---

# 封测在线迁移 Pattern（die/param_measurement 行业补充）

> 启用条件：`config.patterns_enabled` 含 `semicon/online-migration`。
> 通用在线 DDL、分批 backfill、双写切换见 `patterns/db/online-migration.md`；本文件只描述封测大表和测试数据特例。

## 行业大表

| 表/数据 | 规模特征 | 迁移注意点 |
|---------|----------|------------|
| `die` | 单 Lot/wafer 可达数万 die | 按 lot_id/wafer_id/die_id 分片回填 |
| `param_measurement` | 数十到数百参数 × die | 优先列存/分区；避免在线宽表重写 |
| `stdf_raw_file` | 大文件和解析状态 | 保留原始文件 hash，不破坏可追溯 |
| `spc_point` | 时间序列持续增长 | 按时间分区，索引在线创建 |

## die/param 回填规则

1. **分片键**：优先按 `lot_id + wafer_id + die_id`，不要用 OFFSET。
2. **良率口径不变**：迁移期间旧/新表聚合良率必须一致，误差阈值在设计文档写明。
3. **STDF 原始链路**：拆表/迁移后仍能从加工记录追溯到原始 STDF 文件和解析批次。
4. **切读灰度**：报表/大屏读新表前先抽样对账；客户门户先小流量灰度。
5. **不可逆清理延后**：旧列/旧表保留至少一个观察窗口，确认无客户追溯需求后再归档。

## 对账示例

```sql
SELECT lot_id, wafer_id, COUNT(*) die_qty, SUM(CASE WHEN pass_flag=1 THEN 1 ELSE 0 END) pass_qty
FROM new_die_measurement
WHERE lot_id = :lot_id
GROUP BY lot_id, wafer_id;
```

对比旧表同口径结果，差异必须在切读前关闭。

## 关联

- 通用在线迁移：`patterns/db/online-migration.md`
- STDF 数据来源：`patterns/semicon/stdf-parser.md`
- 海量表格：`patterns/semicon/bigdata-table.md`
