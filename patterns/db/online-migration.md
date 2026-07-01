---
id: db/online-migration
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - db/online-migration
external_authority_required: false
---

# Online Migration Pattern（在线 DDL + 分批回填 + 双写切换）

> 启用条件：表行数超过项目阈值、写入不能停机、DDL 可能锁表、需要大批量回填或拆/合表。
> 目标：结构演进可灰度、可对账、可回滚，不用行业身份作为启用条件。

## 编号步骤

1. **变更分级**：加可空列/新索引为低风险；改类型、删列、拆表为高风险，必须设计双写/回滚。
2. **索引在线创建**：
   - PostgreSQL：优先 `CREATE INDEX CONCURRENTLY`
   - MySQL：确认 `ALGORITHM=INPLACE/INSTANT` 能否生效
   - SQLite：小库可离线，大库需维护窗口
3. **加列三步**：加可空列 → 分批 backfill → 验证后加 NOT NULL/默认值约束。
4. **分批回填**：按 `patterns/db/data-backfill-verify.md` 使用主键/时间窗口切片，小事务提交；每批记录影响行数、耗时、失败位置。
5. **双写切换**：破坏性变更走新旧字段/表双写 → 对账 → 灰度切读 → 停旧写 → 清理。
6. **回滚预案**：每个 step 写明回滚 SQL 或开关；不可逆操作必须延后到观察期后执行。
7. **对账证据**：切读前输出行数、聚合、抽样明细一致性证据。

## 加列模板

```sql
ALTER TABLE orders ADD COLUMN new_status VARCHAR(32) NULL;

-- batch job
UPDATE orders
SET new_status = status
WHERE id > :last_id
  AND id <= :next_id
  AND new_status IS NULL;

ALTER TABLE orders ALTER COLUMN new_status SET NOT NULL;
```

## 验收门

| 检查项 | 通过标准 |
|--------|----------|
| 锁风险评估 | DDL 说明是否会锁写 |
| 分批回填 | 有 batch size、断点、sleep、重跑策略和对账 SQL |
| 对账 | 切换前有一致性证据 |
| 回滚 | 每步可回滚或有明确不可逆窗口 |
| 监控 | 回填耗时、失败、延迟有日志/指标 |

## 关键陷阱

| 陷阱 | 后果 | 修复 |
|------|------|------|
| 大表直接 ALTER TYPE | 长时间锁表 | 新列双写迁移 |
| 单事务回填 | WAL/undo 暴涨 | 小批提交 |
| OFFSET 分批 | 越翻越慢/漏数据 | 主键范围或游标 |
| 切读前未对账 | 数据不一致上线 | 强制对账门 |
