# Schema Pre-flight — DB / Domain / ORM 三件套对齐

> 来源：复刻自 JS-CIM 项目级 `schema-preflight` skill。
> 命令通过 `{{config.db.*}}` / `{{config.paths.*}}` 注入。

## 触发条件

涉及 DB 表结构变更、新增/修改 Domain 字段、新增/修改 ORM 列映射时强制执行。

## 三步走

### Step 1: SNAPSHOT（查实际现状）

#### 1.1 查 DB 真实 schema

按 `{{config.db.type}}` 选择查询语句：

| db.type | 查询命令 |
|---------|---------|
| postgresql | `psql ... -c "SELECT column_name, data_type, is_nullable, column_default FROM information_schema.columns WHERE table_schema='{{config.db.schema}}' AND table_name='<TABLE>' ORDER BY ordinal_position;"` |
| mysql | `mysql ... -e "SHOW FULL COLUMNS FROM <TABLE>;"` |
| sqlite | `sqlite3 ... ".schema <TABLE>"` |

#### 1.2 查 Domain 字段

```
Glob: {{config.paths.java_src}}**/<CamelCase>.{{config.stack.language_ext}}
```

提取所有字段定义（按 stack 解析：Java private 字段 / TS 接口属性 / Python dataclass）。

#### 1.3 查 ORM 列映射

仅当 `{{config.stack.orm}}` 为 mybatis / jpa / sqlalchemy 等显式声明时执行：

```
Glob: {{config.paths.java_mapper_xml}}<CamelCase>Mapper.xml  # mybatis
# 或对应 ORM 文件
```

提取 `<resultMap>` / `@Column` / `Column(...)` 中的列名。

#### 1.4 输出三件套对比表

```
| 字段 | DB 列 | Domain 字段 | ORM 列 | 状态 |
| ---- | ----- | ---------- | ----- | ---- |
| ...  | xxx   | xxxField   | xxx   | ✅   |
```

### Step 2: DIFF（规划变更）

输出 Change Manifest（强制要求）：

```markdown
## Change Manifest for <TABLE>
### 新增字段
| 字段名 | DB 类型 | 程序类型 | 默认值 | 约束 | 原因 |

### 修改字段
| 字段名 | 当前 | 改为 | 原因 |

### 需同步更新的文件
- [ ] Domain: <Class>.<ext> — 加字段 + getter/setter（按 stack）
- [ ] ORM: <mapping file> — 加列映射 + insert/update 列
- [ ] DDL: {{config.paths.ddl_dir}}{YYYYMMDD}_NN_<desc>.sql
```

### Step 3: ALIGN（编码后验证）

代码写完后重新执行 Step 1 三个查询，确认：
- [ ] DB 列与 Manifest 一致
- [ ] Domain 字段与 DB 列一一对应
- [ ] ORM 映射与 DB 列一一对应
- [ ] 无孤儿字段（某层有、其他层没有）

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

## 输出格式

```markdown
## Schema Pre-flight Report — <TABLE>

### Snapshot
| 字段 | DB | Domain | ORM | 状态 |

### Manifest（如有变更）
{Change Manifest 内容}

### Verdict
- aligned | needs-fix | blocked
```
