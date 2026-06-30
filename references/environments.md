# 多环境配置覆盖层

`environments` 是 `.dev-flow/config.md` 的可选覆盖层，用于区分 `dev` / `staging` / `prod` 等运行环境。未配置时，dev-flow 只读取顶层配置，旧项目行为不变。

## 合并顺序

1. 顶层配置作为默认配置。
2. 如果存在 `environments.base`，深度合并到顶层配置。
3. 如果设置 `DEVFLOW_ENV=staging`，再深度合并 `environments.staging`；`dev` / `prod` 同理。

字典会递归合并；标量和列表按环境层整体替换。doctor 校验的是合并后的有效配置。

## 示例

```yaml
db:
  type: postgresql
  schema: app_core
  conn_string: "host=local-db port=5432 user=app dbname=app_dev"
  password_env: APP_DB_PASSWORD

environments:
  base:
    db:
      search_path: "app_core, public"
  staging:
    db:
      conn_string: "host=staging-db.internal port=5432 user=app_stage dbname=app_stage"
  prod:
    db:
      conn_string: "host=prod-db.internal port=5432 user=app_prod dbname=app_prod"
```

运行：

```bash
DEVFLOW_ENV=staging python scripts/dev_flow_doctor.py --config .dev-flow/config.md
```

此时有效配置中的 `db.conn_string` 使用 `environments.staging.db.conn_string`，同时保留顶层的 `db.type` 和 `environments.base.db.search_path`。

## sites 与 environments 的边界

- `sites`：多基地、多工厂、多区域等业务部署维度，例如苏州站、马尼拉站。
- `environments`：开发、预发、生产等生命周期维度，例如 `dev`、`staging`、`prod`。

两者正交。多基地项目可以同时有 `sites` 和 `environments`，但不要用 `sites` 表示 `staging`，也不要用 `environments` 表示某个物理基地。

## 安全约定

- 可以在环境层覆盖 `db.conn_string`、端口、路径等非敏感配置。
- 不要在配置文件写数据库密码、token、私钥；只写 `password_env`、`token_env` 这类环境变量名。
- CI 中应显式设置 `DEVFLOW_ENV`，例如 `DEVFLOW_ENV=staging`，避免预发和生产配置混用。
- `DEVFLOW_ENV` 指向不存在的环境时，doctor 必须失败。
