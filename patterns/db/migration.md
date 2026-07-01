---
id: db/migration
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - db/migration
external_authority_required: false
---

# Database Migration Pattern（Flyway / Liquibase / none）

> 启用条件：`.dev-flow/config.md` 配置 `db.migration_tool: flyway|liquibase|none`。目标是让 DDL 变更可排序、可审计、可复跑、可回滚，不再依赖人工记忆执行顺序。

## 通用铁律

1. 已经在任何共享环境执行过的 migration 文件不可修改；后续修复必须新建 migration。
2. 每个 migration 只表达一个清晰目的，文件名和描述能说明业务意图。
3. DDL 文件必须进入代码评审，不能只在数据库手工执行。
4. 上线前必须校验版本表，确认本地、CI、目标环境的已执行版本一致。
5. 失败修复优先写前滚 migration；只有元数据校验错误且 SQL 已确认一致时才允许 repair。
6. `db.migration_tool: none` 时也必须按 `{{config.paths.ddl_dir}}` 保存 SQL，并在 flow-state evidence 记录执行顺序与结果。

## Flyway

### 命名

```text
V{version}__desc.sql
R__desc.sql
```

推荐版本号：

| 场景 | 示例 |
|------|------|
| 业务迭代 | `V2026070101__create_order_table.sql` |
| 同日多条 | `V2026070102__add_order_status_index.sql` |
| 可重复对象 | `R__refresh_order_view.sql` |

规则：

- `V` 后版本必须单调递增，禁止复用版本号。
- 双下划线 `__` 必须保留；描述使用小写下划线。
- `R__` 仅用于视图、函数、存储过程等可重复定义对象，不用于表结构破坏性变更。

### baseline

已有生产库首次接入 Flyway 时：

1. 用 `pg_dump --schema-only` 或等价工具保存当前 schema 快照。
2. 设置明确的 `baselineVersion`，例如 `2026070100`。
3. 执行 `flyway baseline`。
4. 在变更计划中记录 baseline 版本、执行环境、执行人和快照路径。

禁止为了跳过失败 migration 随意 baseline。

### repair

`flyway repair` 只允许处理版本表元数据问题，例如本地文件重命名后校验和需要重新对齐。执行前必须确认：

- 目标环境实际 DDL 与代码库 migration 内容一致。
- 没有失败的业务 DDL 被 repair 掩盖。
- PR / flow-state 记录 repair 原因、命令和版本表前后对比。

### 版本表校验

```sql
SELECT installed_rank, version, description, type, script, checksum, installed_on, success
FROM flyway_schema_history
ORDER BY installed_rank;
```

验收：

- 目标版本全部 `success = true`。
- `script` 与代码库文件名一致。
- 不存在 out-of-order、future、missing 状态。
- CI 与目标环境的最高版本符合发布计划。

## Liquibase

### 命名

推荐按目录和 changeset 分层：

```text
db/changelog/db.changelog-master.yaml
db/changelog/2026/07/01/2026070101_create_order_table.yaml
db/changelog/2026/07/01/2026070102_add_order_status_index.yaml
```

changeset 规则：

```yaml
databaseChangeLog:
  - changeSet:
      id: 2026070101-create-order-table
      author: team-name
      changes:
        - createTable:
            tableName: orders
```

- `id` 必须稳定且全局唯一。
- `author` 使用团队或服务名，不写个人昵称。
- 需要环境区分时使用 `context` / `labels`，不要复制两份相似 changeset。
- 不修改已执行 changeset；修复时追加新的 changeset。

### baseline

已有库接入 Liquibase 时：

1. 生成当前库 changelog 或保存 schema-only 快照。
2. 使用 `changelogSync` 将现状标记为已执行。
3. 记录同步命令、目标环境和 `DATABASECHANGELOG` 快照。

### repair

Liquibase checksum 变化不能直接覆盖。处理顺序：

1. 确认是否误改已执行 changeset。
2. 能恢复原文件就恢复原文件。
3. 需要改变 schema 时追加新 changeset。
4. 只有在元数据确实需要重算且 DDL 已人工确认一致时，才允许 `clearCheckSums`，并记录原因。

### 版本表校验

```sql
SELECT id, author, filename, dateexecuted, orderexecuted, exectype, md5sum
FROM databasechangelog
ORDER BY orderexecuted;
```

验收：

- `exectype` 不含异常失败状态。
- `id + author + filename` 与代码库 changelog 对齐。
- checksum 变化有明确记录。
- 发布前 `liquibase validate` 和 `liquibase status` 通过。

## dev-flow Gate

| 检查项 | 通过标准 |
|--------|----------|
| config | `db.migration_tool` 明确为 `flyway` / `liquibase` / `none` |
| 命名 | Flyway `V{version}__desc.sql` 或 Liquibase changeset id 稳定唯一 |
| baseline | 已有库接入时有 schema 快照和 baseline/changelogSync evidence |
| repair | repair/clearCheckSums 有原因、负责人和版本表前后对比 |
| 版本表 | `flyway_schema_history` 或 `databasechangelog` 与代码库一致 |
| rollback | 破坏性变更有回滚脚本或前滚修复策略 |

## 与在线迁移的关系

大表、在线系统、破坏性 DDL 仍需同时遵守 `patterns/db/online-migration.md`：先做兼容性结构变更，再分批 backfill 和切读，最后清理旧结构。
