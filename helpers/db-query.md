# DB Query Helper

> 来源：复刻自 JS-CIM `db-query`。
> 命令完全来自 `{{config.db.*}}`，按 `{{config.db.type}}` 分支。

## 用法

把表名 / SQL / 问题告诉我，我按下方模板生成命令。

## 命令模板

### PostgreSQL（如 `{{config.db.type}} == postgresql`）

```bash
# 查询表
psql "host={{config.db.conn_string}}" -c "SELECT * FROM {{config.db.schema}}.<table> LIMIT 10;"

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

| ❌ 禁止 | ✅ 正确 |
|---------|--------|
| `psql -c "DELETE ..."` 跳过状态机绕过业务 | 走 service 方法 |
| 多语句 `psql -c "A; B; C"` | 拆开执行（任一失败全回滚问题）|
| 硬编码连接字符串 | 用 `{{config.db.*}}` |
