# DB Query Helper

> 来源：复刻自 JS-CIM `db-query`。
> 命令完全来自 `{{config.db.*}}`，按 `{{config.db.type}}` 分支。

## 用法

把表名 / SQL / 问题告诉我，我按下方模板生成命令。

## 命令模板

### PostgreSQL（如 `{{config.db.type}} == postgresql`）

```bash
# 查询表
psql "{{config.db.conn_string}}" -c "SELECT * FROM {{config.db.schema}}.<table> LIMIT 10;"

# 查表结构
psql "{{config.db.conn_string}}" -c "
  SELECT column_name, data_type, is_nullable, column_default
  FROM information_schema.columns
  WHERE table_schema='{{config.db.schema}}' AND table_name='<table>'
  ORDER BY ordinal_position;"

# 查约束
psql "{{config.db.conn_string}}" -c "
  SELECT conname, pg_get_constraintdef(oid)
  FROM pg_constraint
  WHERE conrelid='{{config.db.schema}}.<table>'::regclass
    AND contype IN ('u','c','f');"

# 查索引
psql "{{config.db.conn_string}}" -c "
  SELECT indexname, indexdef
  FROM pg_indexes
  WHERE schemaname='{{config.db.schema}}' AND tablename='<table>';"
```

认证：依赖 `{{config.db.password_env}}` 环境变量或 `~/.pgpass`（如 `pgpass_required: true`）。

### MySQL

```bash
mysql --defaults-extra-file=<credentials_file> -e "SELECT * FROM <table> LIMIT 10;"
mysql ... -e "SHOW FULL COLUMNS FROM <table>;"
mysql ... -e "SHOW INDEX FROM <table>;"
```

### SQLite

```bash
sqlite3 <db_file> ".schema <table>"
sqlite3 <db_file> "SELECT * FROM <table> LIMIT 10;"
```

## 常见任务模板

### 验证某 SQL 语法

```bash
echo 'EXPLAIN <SQL>;' | psql "{{config.db.conn_string}}"
```

### 查表关联（外键）

```sql
-- postgres
SELECT
  conrelid::regclass AS table_from,
  conname,
  pg_get_constraintdef(oid)
FROM pg_constraint
WHERE confrelid='{{config.db.schema}}.<table>'::regclass;
```

### 数据样本（脱敏）

仅查非敏感列；不要 `SELECT *` 导出含密码 / token 字段。

## 反模式

> **铁律**：凡涉及 DB 的操作，必须输出可直接执行的完整 SQL（见 `phases/_common.md §database-operations`）。
> 生产业务流（前端触发的增删改）走 service / API，由业务校验与事务保护，不用裸 SQL 绕过；
> 开发 / 测试 / 验证 / 清理场景必须给完整可执行 SQL，禁止描述性说明或半成品。

| ❌ 禁止 | ✅ 正确 |
|---------|--------|
| "删除相关数据"（只给描述，没 SQL）| `DELETE FROM {{config.db.schema}}.t_xxx WHERE create_by='E2E';`（完整可执行）|
| 裸 SQL 绕过**生产**业务校验（如生产环境 DELETE 订单）| 生产业务流走 service / API；SQL 仅用于测试 / 验证 / 清理 |
| 缺 schema 的 `SELECT * FROM t_xxx` | 带上 `{{config.db.schema}}.` 前缀 |
| 多语句 `psql -c "A; B; C"` | 拆开逐条执行（任一失败全回滚问题）|
| SQL heredoc 含中文注释（编码风险）| 纯英文注释或无注释 |
| 硬编码连接字符串 | 用 `{{config.db.*}}` |
