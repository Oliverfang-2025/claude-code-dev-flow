# Schema 预检规则

> 通用规则 — 适用于所有使用 dev-flow 的项目。
> 项目级真源：`.claude/rules/schema-preflight.md`（缺失时降级读本文件）。

## 适用范围

约束所有涉及表结构 / 字段类型 / 约束 / 索引描述的 phase（design / plan / implement）。
铁律：禁止凭记忆写字段类型、约束、索引。

## Step 0: SNAPSHOT-REVERT（破坏性 DDL 前必做）

任何 `[ALTER-TYPE]`、`[DROP]`、重命名、拆表/并表、批量重写数据前，必须先保存 schema 快照并生成配套 down.sql：

- PostgreSQL：`pg_dump --schema-only -t {表名} > {{config.paths.reports_dir}}schema/{表名}.{YYYYMMDDHHmmss}.before.sql`
- MySQL：`mysqldump --no-data {DB} {表名} > {{config.paths.reports_dir}}schema/{表名}.{YYYYMMDDHHmmss}.before.sql`
- SQLite：`sqlite3 {DB} ".schema {表名}" > {{config.paths.reports_dir}}schema/{表名}.{YYYYMMDDHHmmss}.before.sql`
- down.sql：`{{config.paths.ddl_dir}}{YYYYMMDD}_NN_<desc>.down.sql`

没有 SNAPSHOT 和 down.sql 的破坏性 DDL 直接阻断。

## Step 1: SNAPSHOT（写表结构前必做）

描述任何既有表的字段/类型/约束/索引前，必须先抓取数据库实际 schema 作为 SNAPSHOT：

| db.type | 字段 / DDL 快照 | 索引快照 |
|---------|-----------------|----------|
| postgresql | `psql -c "\d+ {表名}"` 或 `pg_dump --schema-only -t {表名}` | `psql -c "\di+ {表名}_*"` 或 `SELECT schemaname, tablename, indexname, indexdef FROM pg_indexes WHERE schemaname='{{config.db.schema}}' AND tablename='{表名}' ORDER BY indexname;` |
| mysql | `SHOW FULL COLUMNS FROM {表名};` | `SHOW INDEX FROM {表名};` |
| sqlite | `.schema {表名}` | `SELECT name, sql FROM sqlite_master WHERE type='index' AND tbl_name='{表名}' ORDER BY name;` |

SNAPSHOT 存入设计文档 §4.2 表结构定义的"DDL（必须可执行）"块上方，标注 `-- 来自 DB 实际 schema（YYYY-MM-DD 抓取）`。

## Step 2: 写表结构的强制项

| 必填项 | 禁止行为 |
|--------|---------|
| 字段类型（含精度/长度） | 凭记忆写 `varchar` 不写长度 |
| NOT NULL / DEFAULT / CHECK | 漏写约束 |
| 主键 / 唯一约束 / 外键 | 只写"主键自增"不写约束名 |
| 索引（含部分索引 WHERE） | 漏写 WHERE del_flag=0 |
| 字段注释（COMMENT ON COLUMN） | 漠视业务语义注释 |
| DDL 必须可执行 | 只给字段表格不给 DDL（违反 _common §database-operations） |

## Step 3: 变更类型标注

DDL 改动每条标注类型，便于 review 与回滚：

| 标注 | 含义 | 兼容性 |
|------|------|--------|
| `[NEW]` | 新增字段/表 | 向后兼容 |
| `[ALTER-TYPE]` | 改字段类型 | **需双写/灰度**，标注风险 |
| `[DROP]` | 删字段 | **破坏性**，必须确认无调用方 |
| `[INDEX]` | 新增/调整索引 | 必须说明覆盖查询场景；大表用在线创建（如 PostgreSQL `CONCURRENTLY`） |
| `[DATA]` | DML 数据修复 | 必须附回滚脚本 |

Manifest 的 `[INDEX]` 项必须包含：

| 必填项 | 说明 |
|--------|------|
| 索引名 | 命名稳定，可从名称看出表和字段 |
| 表/字段 | 单列、联合列、表达式索引都要列明 |
| 类型/WHERE | btree/hash/gin/唯一/部分索引 WHERE 等 |
| 覆盖查询场景 | 对应列表查询、唯一校验、JOIN、ORDER BY 或软删除条件 |
| 兼容性 | 大表在线创建、锁表风险、回滚方式 |

## Step 4: ALIGN（写完后重查）

DDL / Domain / ORM 写完后，必须重跑 Step 1 的字段与索引快照，并确认：

- [ ] DB 列与 Manifest 一致
- [ ] Domain 字段与 DB 列一一对应
- [ ] ORM 映射与 DB 列一一对应
- [ ] DB 索引与 Manifest `[INDEX]` 项一致
- [ ] 索引与查询场景匹配（WHERE / JOIN / ORDER BY / UNIQUE / 软删除条件）
- [ ] 无重复、无效或高代价索引；必要时附 `EXPLAIN` / `EXPLAIN ANALYZE` / `EXPLAIN QUERY PLAN`

## 反模式（命中即返工）

| 反模式 | 正确做法 |
|--------|---------|
| "users 表有 id/name/email 三个字段" | SNAPSHOT 实际 schema，含类型/约束 |
| `ALTER TABLE ADD COLUMN x VARCHAR` 无长度 | 写 `VARCHAR(64)` 并说明依据 |
| 改字段类型直接 ALTER | 双写灰度，见 `[ALTER-TYPE]` |
| 只给字段表格不给 DDL | DDL 必须可执行（_common §database-operations 铁律） |
| 只写 `CREATE INDEX idx_xxx` 不说明查询 | `[INDEX]` Manifest 绑定查询场景并在 ALIGN 中校验 |
| 破坏性 DDL 没有 down.sql | 先做 SNAPSHOT-REVERT，再按 `patterns/db/schema-evolution.md` 前向兼容顺序输出 |

## 与 _common §database-operations 的关系

本规则是 §database-operations 铁律"必须输出可执行 SQL"的**预检层**——
写之前先 SNAPSHOT，写之后保证可执行。两者叠加，杜绝凭记忆写 schema。
