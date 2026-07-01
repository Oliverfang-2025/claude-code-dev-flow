# Schema Pre-flight — DB / Domain / ORM 三件套对齐

> 来源：复刻自 JS-CIM 项目级 `schema-preflight` skill。
> 命令通过 `{{config.db.*}}` / `{{config.paths.*}}` 注入。

## 触发条件

涉及 DB 表结构变更、新增/修改 Domain 字段、新增/修改 ORM 列映射时强制执行。

## 流程

### Step 0: SNAPSHOT-REVERT（ALTER / DROP 前置）

任何 `[ALTER-TYPE]`、`[DROP]`、重命名、拆表/并表、批量重写数据前，必须先产出回滚快照和配套 down 脚本：

| db.type | schema 快照命令 | down 脚本 |
|---------|-----------------|-----------|
| postgresql | `pg_dump --schema-only -t <TABLE> > {{config.paths.reports_dir}}schema/<TABLE>.<YYYYMMDDHHmmss>.before.sql` | `{{config.paths.ddl_dir}}{YYYYMMDD}_NN_<desc>.down.sql` |
| mysql | `mysqldump --no-data <DB> <TABLE> > {{config.paths.reports_dir}}schema/<TABLE>.<YYYYMMDDHHmmss>.before.sql` | `{{config.paths.ddl_dir}}{YYYYMMDD}_NN_<desc>.down.sql` |
| sqlite | `sqlite3 <DB> ".schema <TABLE>" > {{config.paths.reports_dir}}schema/<TABLE>.<YYYYMMDDHHmmss>.before.sql` | `{{config.paths.ddl_dir}}{YYYYMMDD}_NN_<desc>.down.sql` |

要求：

- down.sql 必须能说明如何撤回本次 DDL；不可逆步骤必须写前滚修复策略和风险接受人。
- PostgreSQL `CREATE INDEX CONCURRENTLY` 不能包在事务里；MySQL 多数 DDL 隐式提交；SQLite 复杂 ALTER 常需重建表。Manifest 必须标注事务边界。
- 没有 SNAPSHOT 和 down.sql 的破坏性变更直接 `blocked`。

### Step 1: SNAPSHOT（查实际现状）

#### 1.1 查 DB 真实 schema

按 `{{config.db.type}}` 选择查询语句；字段、索引和约束必须同时抓取：

| db.type | 字段查询 | 索引查询 | 约束查询 |
|---------|----------|----------|----------|
| postgresql | `psql ... -c "SELECT column_name, data_type, character_maximum_length, numeric_precision, numeric_scale, is_nullable, column_default FROM information_schema.columns WHERE table_schema='{{config.db.schema}}' AND table_name='<TABLE>' ORDER BY ordinal_position;"` | `psql ... -c "SELECT schemaname, tablename, indexname, indexdef FROM pg_indexes WHERE schemaname='{{config.db.schema}}' AND tablename='<TABLE>' ORDER BY indexname;"` | `psql ... -c "SELECT con.conname, con.contype, pg_get_constraintdef(con.oid) AS definition FROM pg_constraint con JOIN pg_class rel ON rel.oid=con.conrelid JOIN pg_namespace nsp ON nsp.oid=rel.relnamespace WHERE nsp.nspname='{{config.db.schema}}' AND rel.relname='<TABLE>' ORDER BY con.conname;"` |
| mysql | `mysql ... -e "SHOW FULL COLUMNS FROM <TABLE>;"` | `mysql ... -e "SHOW INDEX FROM <TABLE>;"` | `mysql ... -e "SELECT tc.CONSTRAINT_NAME, tc.CONSTRAINT_TYPE, kcu.COLUMN_NAME, kcu.REFERENCED_TABLE_NAME, kcu.REFERENCED_COLUMN_NAME, rc.UPDATE_RULE, rc.DELETE_RULE, cc.CHECK_CLAUSE FROM information_schema.TABLE_CONSTRAINTS tc LEFT JOIN information_schema.KEY_COLUMN_USAGE kcu ON tc.CONSTRAINT_SCHEMA=kcu.CONSTRAINT_SCHEMA AND tc.CONSTRAINT_NAME=kcu.CONSTRAINT_NAME AND tc.TABLE_NAME=kcu.TABLE_NAME LEFT JOIN information_schema.REFERENTIAL_CONSTRAINTS rc ON tc.CONSTRAINT_SCHEMA=rc.CONSTRAINT_SCHEMA AND tc.CONSTRAINT_NAME=rc.CONSTRAINT_NAME LEFT JOIN information_schema.CHECK_CONSTRAINTS cc ON tc.CONSTRAINT_SCHEMA=cc.CONSTRAINT_SCHEMA AND tc.CONSTRAINT_NAME=cc.CONSTRAINT_NAME WHERE tc.TABLE_SCHEMA='<DB>' AND tc.TABLE_NAME='<TABLE>' ORDER BY tc.CONSTRAINT_NAME;"` |
| sqlite | `sqlite3 ... ".schema <TABLE>"` | `sqlite3 ... "SELECT name, sql FROM sqlite_master WHERE type='index' AND tbl_name='<TABLE>' ORDER BY name;"` | `sqlite3 ... "PRAGMA foreign_key_list('<TABLE>'); PRAGMA index_list('<TABLE>'); SELECT sql FROM sqlite_master WHERE type='table' AND name='<TABLE>';"` |

#### 1.2 查 Domain 字段

```
Glob: {{config.paths.java_src}}**/<CamelCase>.{{config.stack.language_ext}}
```

提取所有字段定义与校验注解（按 stack 解析）：

| stack | 字段 | 约束来源 |
|-------|------|----------|
| Java | `private Xxx field;` | `@NotNull` / `@NotBlank` / `@Size` / `@Digits` / `@Min` / `@Max` / `@Pattern` / enum 类型 |
| TypeScript | interface / type 属性 | required/optional、literal union、zod/yup/valibot schema（如项目使用） |
| Python | dataclass / pydantic model | required、`Field(max_length=...)`、validator、Enum |

#### 1.3 查 ORM 列映射

仅当 `{{config.stack.orm}}` 为 mybatis / jpa / sqlalchemy 等显式声明时执行：

```
Glob: {{config.paths.java_mapper_xml}}<CamelCase>Mapper.xml  # mybatis
# 或对应 ORM 文件
```

提取 `<resultMap>` / `@Column` / `Column(...)` 中的列名与 ORM 约束信号：

| ORM | 必抓信息 |
|-----|----------|
| MyBatis | resultMap、insert/update/select 列、关联查询、唯一校验 SQL、TypeHandler |
| JPA | `@Column(nullable, length, precision, scale, unique)`、`@JoinColumn(nullable, foreignKey)`、`@Table(uniqueConstraints)`、`@Enumerated` |
| SQLAlchemy | `Column(nullable, unique)`、`ForeignKey(ondelete/onupdate)`、`CheckConstraint`、`UniqueConstraint`、Enum 类型 |

#### 1.4 输出三件套 + 索引 + 约束对比表

```
| 字段 | DB 列 | Domain 字段 | ORM 列 | 状态 |
| ---- | ----- | ---------- | ----- | ---- |
| ...  | xxx   | xxxField   | xxx   | ✅   |

| 索引 | DB 定义 | 覆盖查询场景 | 状态 |
| ---- | ------- | ------------ | ---- |
| ...  | CREATE INDEX ... | WHERE / JOIN / ORDER BY / UNIQUE | ✅ |

| 约束 | DB 定义 | Domain 注解/类型 | ORM 映射 | 状态 |
| ---- | ------- | -------------- | -------- | ---- |
| NOT NULL user.name | is_nullable=NO | @NotBlank | @Column(nullable=false) | ✅ |
| UNIQUE uk_user_email | UNIQUE(email) | 业务唯一字段说明 | @Table(uniqueConstraints=...) | ✅ |
| CHECK ck_status | status IN (...) | enum / @Pattern | TypeHandler / Enum mapping | ✅ |
| FK fk_order_user | user_id -> user(id) ON DELETE RESTRICT | @NotNull userId | @JoinColumn(nullable=false) | ✅ |
```

约束比对规则：

| DB 约束 | Domain 必须 | ORM 必须 |
|---------|-------------|----------|
| `NOT NULL` | Java `@NotNull` / `@NotBlank`，TS/Python 必填；如 DB 允许 NULL 但业务必填，要说明差异 | `nullable=false` 或 mapper insert/update 不写入 NULL |
| `varchar(N)` / `numeric(p,s)` | `@Size(max=N)` / `@Digits(integer, fraction)` 或等价 schema | `length=N` / `precision=p, scale=s` |
| `UNIQUE` / partial unique | 标注业务唯一语义；应用层重复提交给友好错误 | ORM uniqueConstraints 或 MyBatis 唯一校验 SQL；partial 条件必须写清 |
| `CHECK` enum/range | enum 类型、`@Pattern`、`@Min/@Max` 或字典约束说明 | Enum mapping / TypeHandler / CheckConstraint 与 DB 枚举一致 |
| `FOREIGN KEY` | 引用 ID 的必填/可空语义与 DB 一致 | `@JoinColumn` / `ForeignKey` / mapper 关联列一致；`ON DELETE/UPDATE` 显式标注 |

### Step 2: DIFF（规划变更）

输出 Change Manifest（强制要求）：

```markdown
## Change Manifest for <TABLE>
### 新增字段
| 字段名 | DB 类型 | 程序类型 | 默认值 | 约束 | 原因 |

### 修改字段
| 标注 | 字段名 | 当前 | 改为 | 原因 | down.sql | 事务边界 |
|------|--------|------|------|------|----------|----------|
| `[ALTER-TYPE]` | xxx | varchar(32) | varchar(64) | 业务编码扩展 | <path>.down.sql | transactional / implicit-commit / forward-only |
| `[DROP]` | old_col | exists | drop | 跨版本无人使用 | <path>.down.sql | forward-only |

### 索引变更
| 标注 | 索引名 | 表/字段 | 类型/WHERE | 覆盖查询场景 | 兼容性 |
|------|--------|---------|------------|--------------|--------|
| `[INDEX]` | idx_xxx | col_a,col_b | btree / partial WHERE | 列表查询 / 唯一校验 / 关联查询 | 大表需在线创建 |

### 约束变更
| 标注 | 约束名 | 类型 | DB 定义 | Domain 对齐 | ORM 对齐 | 兼容性 |
|------|--------|------|---------|-------------|----------|--------|
| `[CONSTRAINT]` | ck_xxx_status | CHECK | status IN ('draft','done') | enum Status / @Pattern | TypeHandler / Enum mapping | 新值需兼容旧代码 |
| `[CONSTRAINT]` | uk_xxx_code | UNIQUE | UNIQUE(code) | 业务唯一语义 + 友好错误 | uniqueConstraints / 唯一校验 SQL | 先清脏数据再添加 |
| `[CONSTRAINT]` | fk_xxx_user | FK | user_id REFERENCES user(id) ON DELETE RESTRICT | userId @NotNull | @JoinColumn(nullable=false) | 级联行为需业务确认 |

### 需同步更新的文件
- [ ] Domain: <Class>.<ext> — 加字段 + getter/setter（按 stack）
- [ ] ORM: <mapping file> — 加列映射 + insert/update 列
- [ ] DDL: {{config.paths.ddl_dir}}{YYYYMMDD}_NN_<desc>.sql
- [ ] Down SQL: {{config.paths.ddl_dir}}{YYYYMMDD}_NN_<desc>.down.sql（`[ALTER-TYPE]` / `[DROP]` 必填）

### Schema 演进顺序（强制）
| 顺序 | 阶段 | DDL / 代码动作 | Evidence |
|------|------|----------------|----------|
| 1 | EXPAND | 加可空列/新表/兼容索引；默认值必须安全 | DDL + SNAPSHOT |
| 2 | DEPLOY | 应用兼容新旧 schema，必要时双读/双写 | commit / feature flag |
| 3 | BACKFILL | 小批量回填，记录断点和对账 | row count / checksum |
| 4 | ENFORCE | 数据满足后再加 NOT NULL / UNIQUE / FK / 切读 | 约束验证 / E2E |
| 5 | CONTRACT | 跨版本确认无调用方后删除旧列/旧表 | grep / telemetry / down.sql |
```

### Step 3: ALIGN（编码后验证）

代码写完后重新执行 Step 1 三个查询，确认：
- [ ] DB 列与 Manifest 一致
- [ ] Domain 字段与 DB 列一一对应
- [ ] ORM 映射与 DB 列一一对应
- [ ] DB 索引与 Manifest `[INDEX]` 项一致
- [ ] 索引与查询场景匹配（WHERE / JOIN / ORDER BY / UNIQUE / 软删除条件）
- [ ] DB 约束与 Manifest `[CONSTRAINT]` 项一致
- [ ] `NOT NULL` / 长度 / 精度与 Domain 注解、ORM nullable/length/precision 一致
- [ ] `UNIQUE` / partial unique 与业务唯一语义、ORM unique 映射或唯一校验 SQL 一致
- [ ] `CHECK` 枚举/范围与 Domain enum/校验注解、ORM enum/typehandler 一致
- [ ] `FOREIGN KEY` 的引用列、`ON DELETE`、`ON UPDATE` 与 Domain 引用语义、ORM 关联映射一致
- [ ] 无孤儿字段（某层有、其他层没有）
- [ ] 无重复、无效或高代价索引；必要时附 `EXPLAIN` / `EXPLAIN ANALYZE` / `EXPLAIN QUERY PLAN`
- [ ] `[ALTER-TYPE]` / `[DROP]` 有 Step 0 schema 快照和配套 down.sql
- [ ] Manifest 按 `patterns/db/schema-evolution.md` 的前向兼容顺序输出

有偏差 → 立即修，不留下次。

## Step 4: ALIGN-ALL（前端 + 菜单 + API 对齐，可选）

仅当 `{{config.stack.frontend}}` 已配置时执行：

### 4.1 前端表单 ↔ DB 约束

| DB 约束 | 前端必须 |
|---------|---------|
| NOT NULL | rules.required + 红星 |
| UNIQUE   | submit 防抖 + 后端友好提示映射 |
| CHECK enum | 前端下拉用字典而非硬编码 |
| varchar(N) | maxlength="N" |
| numeric(p,s) | precision="s" |

### 4.2 菜单 ↔ 角色授权（如 `{{config.permissions.*}}` 已配置）

新菜单 INSERT 必须**同一 SQL 文件**同步授权 `{{config.permissions.role_menu_table}}`，否则非 admin 用户访问 404。

### 4.3 后端 API 返回类型 ↔ 前端取值

新建 / 编辑接口必须返回完整对象（含主键 ID），不能返回 affected_rows，否则前端 wizard 第二步拿不到 ID。

## 硬性红线

| 规则 | 违反后果 |
|------|---------|
| 禁止凭记忆写表结构 | 设计文档 / 代码引用必须附 `(verified via {{config.db.type}})` |
| 禁止只改一层 | 改 DB 必须同步改 Domain + ORM；反之亦然 |
| 禁止 ALTER 后不验证 | 每个 DDL 执行后立即重查 information_schema |
| 禁止只加索引不写查询场景 | Manifest `[INDEX]` 必须说明覆盖的 WHERE / JOIN / ORDER BY / UNIQUE 场景 |
| 禁止只加约束不做三件套对齐 | Manifest `[CONSTRAINT]` 必须说明 DB ↔ Domain ↔ ORM 对齐证据 |
| 禁止 FK 级联行为默认隐含 | `ON DELETE` / `ON UPDATE` 必须显式写出并由业务确认 |
| 禁止 CHECK/UNIQUE 只靠应用约定 | DB 约束、Domain 校验、ORM 映射或唯一校验 SQL 必须互相解释 |
| 禁止破坏性 DDL 无回滚 | `[ALTER-TYPE]` / `[DROP]` 必须附 schema 快照和 down.sql |
| 禁止跳过前向兼容顺序 | 加列可空+DEFAULT → 部署 → backfill → 加 NOT NULL/约束 → 跨版本删旧列 |

## 输出格式

```markdown
## Schema Pre-flight Report — <TABLE>

### Snapshot-Revert
| 对象 | before snapshot | down.sql | 事务边界 |

### Snapshot
| 字段 | DB | Domain | ORM | 状态 |

| 索引 | DB 定义 | 覆盖查询场景 | 状态 |

| 约束 | DB 定义 | Domain 注解/类型 | ORM 映射 | 状态 |

### Manifest（如有变更）
{Change Manifest 内容}

### Verdict
- aligned | needs-fix | blocked
```
