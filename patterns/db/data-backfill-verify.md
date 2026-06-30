---
id: db/data-backfill-verify
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - db/data-backfill-verify
external_authority_required: false
---

# Data Backfill Verify Pattern（分批回填 + 对账校验）

> 启用条件：历史数据补齐、新旧字段双写切换、拆表/并表、修复脏数据、迁移枚举或批量重算派生字段。
> 目标：回填可暂停、可重跑、可对账，不靠一次性大事务赌线上稳定性。

## 1. 分批策略

| 策略 | 适用 | 要求 |
|------|------|------|
| 主键范围 | 单调递增主键、普通业务表 | `id > last_id AND id <= next_id`，每批提交 |
| 复合游标 | 按时间追加、同一时间多行 | `(created_at, id) > (:last_created_at, :last_id)` |
| 业务分片 | 多租户、站点、月份分区 | 每个分片独立断点和重跑记录 |
| 影子表 | 拆表/并表、大规模重算 | 先写新表，对账后切读 |

禁止 `OFFSET` 翻页回填；数据变化时会越跑越慢并可能漏处理。

## 2. 执行模板

```sql
-- checkpoint table
CREATE TABLE IF NOT EXISTS backfill_checkpoint (
  job_name      VARCHAR(128) PRIMARY KEY,
  last_id       BIGINT NOT NULL DEFAULT 0,
  status        VARCHAR(20) NOT NULL,
  updated_rows  BIGINT NOT NULL DEFAULT 0,
  last_error    TEXT NULL,
  updated_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- one batch
UPDATE target_table
SET new_col = old_col
WHERE id > :last_id
  AND id <= :next_id
  AND new_col IS NULL;
```

执行规则：

1. batch size 从小开始，按锁等待、复制延迟、CPU、IO 调整。
2. 每批独立事务，提交后更新 checkpoint。
3. 批次之间 sleep，避免持续压满主库。
4. 更新条件必须幂等，例如 `new_col IS NULL` 或 `new_col <> expected`。
5. 失败后从 checkpoint 继续；禁止人工改 SQL 跳过失败区间。

## 3. 对账校验

| 校验 | SQL 示例 | 通过标准 |
|------|----------|----------|
| 行数 | `SELECT COUNT(*) FROM source WHERE condition` vs target | 应处理行数等于已处理行数 |
| 空值 | `SELECT COUNT(*) FROM target WHERE new_col IS NULL AND condition` | 结果为 0 或有白名单解释 |
| 聚合 | `SUM(amount)`、`COUNT(DISTINCT key)` 新旧对比 | 差异为 0 或在可解释误差内 |
| checksum | `md5(string_agg(...))` / 分片 hash | 每个分片一致 |
| 抽样 | 随机 N 条 + 边界 ID | 源字段、目标字段、审计字段一致 |

对账 SQL 必须进入设计文档或 migration evidence；只写“已验证”不算通过。

## 4. 切换前断言

```sql
-- no missing values
SELECT COUNT(*) AS missing_count
FROM target_table
WHERE new_col IS NULL
  AND deleted = false;

-- aggregate parity
SELECT
  SUM(old_amount) AS old_sum,
  SUM(new_amount) AS new_sum,
  SUM(old_amount) - SUM(new_amount) AS diff
FROM target_table
WHERE business_date BETWEEN :start AND :end;
```

切读、加 NOT NULL、加 UNIQUE/CHECK/FK 前必须先跑断言；断言失败时进入 BLOCKED，不允许“上线后补数据”。

## Gate 清单

| 检查项 | 通过标准 |
|--------|----------|
| 分批 | 主键/游标/业务分片明确，batch size 和 sleep 可配置 |
| 断点 | checkpoint 可重跑，不丢批次 |
| 幂等 | 重复执行不会重复加总、重复插入或覆盖人工修正 |
| 对账 | COUNT、聚合、checksum 或抽样至少两类证据 |
| 约束 | 数据满足后才收紧 NOT NULL / UNIQUE / FK / CHECK |
| 回滚 | 有 before snapshot、反向修复或 forward-only 风险接受 |
| 观测 | 记录批次、影响行数、耗时、失败位置和剩余量 |
