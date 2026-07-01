---
id: db/schema-evolution
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - db/schema-evolution
external_authority_required: false
---

# Schema Evolution Pattern（前向兼容 DDL）

> 适用范围：表结构演进、字段类型变更、拆表/并表、旧字段下线、在线回填。目标是让数据库先兼容新旧代码，再逐步收紧约束，避免一次性破坏线上运行。

## 前向兼容铁律顺序

1. **EXPAND：加兼容结构**
   - 新字段先允许 `NULL`，默认值必须安全。
   - 新索引、新表、新约束先以不破坏旧代码为前提。
   - 不在第一步改类型、重命名或删除旧字段。
2. **DEPLOY：部署兼容代码**
   - 应用代码能同时读旧字段和新字段。
   - 写路径需要时双写；读路径可用 feature flag 灰度切换。
3. **BACKFILL：分批回填**
    - 按主键/时间窗口小批量提交。
    - 记录断点、影响行数、耗时和失败位置。
    - 每批后做 count/checksum/抽样对账。
    - 具体执行模板见 `patterns/db/data-backfill-verify.md`。
4. **ENFORCE：收紧约束**
   - 数据验证通过后再加 `NOT NULL`、`UNIQUE`、`FK`、CHECK 或切换唯一索引。
   - 大表加索引遵守 `patterns/db/online-migration.md` 的在线创建规则。
5. **CONTRACT：跨版本清理**
   - 至少一个发布周期确认无旧代码读写。
   - grep、日志/指标、DB 查询都证明旧字段无人使用后，才删除旧列/旧表。
   - 删除必须有 Step 0 快照和 down.sql，或明确 forward-only 风险接受。

## 常见变更模板

### 加 NOT NULL 字段

```sql
-- 1. EXPAND
ALTER TABLE orders ADD COLUMN source VARCHAR(32) NULL DEFAULT 'manual';

-- 2. BACKFILL
UPDATE orders
SET source = 'manual'
WHERE source IS NULL
  AND id > :last_id
  AND id <= :next_id;

-- 3. ENFORCE
ALTER TABLE orders ALTER COLUMN source SET NOT NULL;
```

### 修改字段类型

不要直接 `ALTER COLUMN TYPE`。使用新字段双写：

1. 新增 `amount_decimal NUMERIC(18,2) NULL`。
2. 代码同时写 `amount` 和 `amount_decimal`。
3. 分批回填并对账。
4. 切读到新字段。
5. 跨版本删除旧字段。

### 重命名字段

不要直接 rename。使用新字段：

1. 新增新名字字段。
2. 双写旧字段和新字段。
3. 回填历史数据。
4. 切读新字段。
5. 跨版本删除旧字段。

## SNAPSHOT-REVERT

破坏性变更前必须生成：

| 产物 | 要求 |
|------|------|
| before snapshot | PostgreSQL 用 `pg_dump --schema-only -t <TABLE>`；MySQL 用 `mysqldump --no-data`；SQLite 用 `.schema` |
| up.sql | 正向 DDL，按演进顺序拆成可审查步骤 |
| down.sql | 回滚 DDL 或前滚修复策略；不可逆时写风险接受人和过期时间 |
| evidence | 回填断点、对账结果、约束验证、调用方清理证明 |

## 事务边界

| 数据库 | 注意事项 |
|--------|----------|
| PostgreSQL | 多数 DDL 可事务化；`CREATE INDEX CONCURRENTLY` 不能放在事务块里 |
| MySQL | 多数 DDL 隐式提交；必须把回滚设计为前滚修复或反向 DDL |
| SQLite | 复杂 ALTER 常通过建新表、复制、重命名实现；需要维护窗口或离线迁移 |

## Gate 清单

| 检查项 | 通过标准 |
|--------|----------|
| 顺序 | Manifest 按 EXPAND → DEPLOY → BACKFILL → ENFORCE → CONTRACT 输出 |
| 回滚 | `[ALTER-TYPE]` / `[DROP]` 有 before snapshot 和 down.sql |
| 对账 | backfill 有行数、聚合、checksum 或抽样核对 SQL |
| 约束 | NOT NULL / UNIQUE / FK 在数据满足后才添加 |
| 清理 | 删除旧列前有跨版本调用方清理证据 |
