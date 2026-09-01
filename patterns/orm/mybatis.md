# MyBatis CRUD Patterns

> 启用条件：`{{config.stack.orm}} == mybatis`。来源：复刻自 OSAT-X `mybatis-crud-patterns`。

## 6 步规范（Mapper XML 完整性）

每个 Mapper XML **必须**含以下 6 个 SQL/区块：

| # | 块 | 关键点 |
|---|----|------|
| 1 | `<resultMap>` | 列名 → 属性名映射；下划线↔驼峰显式或 `mapUnderscoreToCamelCase=true` |
| 2 | `<sql id="BaseColumnList">` | 复用列清单，避免每个 select 重写 |
| 3 | `<insert>` | `keyProperty` + `keyColumn` + `useGeneratedKeys="true"` 三者一致 |
| 4 | `<update>` | 字段 SET 列与 insert 对齐；最好用 `<set>` + `<if>` 包裹避免空更新 |
| 5 | `<select id="selectXxxByXxxId">` | 单实体查询，用 `#{id}` |
| 6 | `<select id="selectXxxList">` | 列表查询，配合 `<where>` + `<if>` |

## Domain 实体规范

- ❌ 禁用 `@Data` Lombok（项目规范，原因：序列化兼容性）
- ✅ 手写 getter/setter（IDE 生成）
- ✅ 验证注解放在字段上（`@NotNull` / `@Size`）
- ✅ `toString()` 显式实现，**字段加减时同步更新**

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| INSERT 后 ID=0 | `keyColumn` 缺失或与 DB 主键列名不匹配 | 加 `keyColumn="实际主键列名"` |
| 字段读出来 null | resultMap 缺该列映射，或下划线↔驼峰不一致 | 补 `<result column="x_id" property="xId"/>` |
| 新加字段没保存 | insert/update SQL 列清单未同步 | 6 步同步：resultMap + insert + update + 列对齐 |
| `<if>` 字符串误判 | 仅 `test="x != null"` 漏判空字符串 | `test="x != null and x != ''"` |
| `${}` SQL 注入 | 用 `${}` 拼接用户输入 | 改 `#{}` 参数化 |

## PostgreSQL 特有写法（如 `{{config.db.type}} == postgresql`）

- JSONB 字段：`jdbcType=OTHER` + 自定义 TypeHandler
- Array 字段：`jdbcType=ARRAY`
- `ON CONFLICT` 语义可在 `<insert>` 中使用，但要注意 RETURNING 子句

## MySQL 特有

- `<insert>` 末尾不加分号（MyBatis 已自动包裹）
- `LIMIT` 分页用 `RowBounds` 或显式 `${start}, ${end}`（仅当来源可信）

## 关联检查（Schema Pre-flight 联动）

每次新增 / 修改字段后必须：
1. 跑 `verifiers/schema-preflight.md` Step 1 SNAPSHOT
2. 三件套对齐表 100% ✅ 才视为完成
