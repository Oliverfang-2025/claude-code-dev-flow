# Quality Gate — 代码质量门禁（编排器）

> 来源：复刻自 JS-CIM 项目级 `quality-gate` skill（Pattern: Domain-specific Intelligence）。
> 设计原则：通用检查项内嵌；项目特定规则委托给 `patterns/*` 子库。

## 用法

将待检查文件路径或 git diff 提供给本 verifier，按下方清单逐项扫描。
按 `{{config.patterns_enabled}}` 启用对应的 stack 专属 pattern 库。

## 通用检查（所有 stack 启用）

### ✅ NPE / 空值防护

- [ ] 从 DB / 外部 API 取出的对象使用前判 null
- [ ] 集合遍历前判空（`isEmpty()` / `isNotEmpty()` / `len() == 0`）
- [ ] 字符串比较常量在前（`"literal".equals(var)` 模式，避免 var 为 null 时 NPE）
- [ ] 链式调用避免 NPE（Optional / `?.` / 显式判空）

### ✅ SQL 注入防护

- [ ] 所有 SQL 用参数化查询（`?` / `$1` / `:param` / `#{param}`）
- [ ] 禁止字符串拼接构造 SQL（`"WHERE id=" + userInput`）
- [ ] ORM 中禁用 raw query 拼接用户输入（MyBatis `${}` / Sequelize `literal`）

### ✅ 命名规范

- [ ] 类 / 接口名 PascalCase；方法 / 变量名 camelCase（语言可变）
- [ ] 常量全大写下划线（`MAX_RETRY_COUNT`）
- [ ] DB 表 / 列下划线（`order_no`），ORM 字段驼峰（`orderNo`）映射对齐

### ✅ 错误处理

- [ ] 业务异常用语义化类型（不是 `RuntimeException` / `Exception` 这种泛型）
- [ ] 错误信息面向业务人员可读（不直接 `e.getMessage()` 透传）
- [ ] 全局异常处理器覆盖未捕获异常 + 统一返回结构

### ✅ 安全

- [ ] 无硬编码密码 / API key / token
- [ ] 用户输入做 XSS 转义（前端 `v-html` 谨慎用）
- [ ] CSRF 防护按框架默认启用

### ✅ 资源管理

- [ ] DB 连接 / 文件 / 流用 try-with-resources / `with` / `defer`
- [ ] 大集合处理避免一次性 load 全表

## Stack 专属检查（按 `config.stack` 启用）

### Java + JDK 8

如 `{{config.stack.language}} == java && {{config.stack.jvm_version}} == 8`：

→ Read `patterns/language/jdk8-compat.md`，检查清单注入

### MyBatis ORM

如 `{{config.stack.orm}} == mybatis`：

→ Read `patterns/orm/mybatis.md`，检查 6 步规范（resultMap / insert keyColumn / insert+update 列对齐 / `<if>` 字符串非空 / `${}` vs `#{}` / 下划线↔驼峰）

### Vue 2 + Element UI

如 `{{config.stack.frontend}} == vue2-element`：

→ Read `patterns/frontend/vue2-element.md`，检查反应式陷阱 / Date 序列化 / Element UI Table 列宽 / Dialog 关闭重置等

### RuoYi 错误处理

如 `{{config.stack.backend_framework}} == ruoyi`：

→ Read `patterns/backend/ruoyi-error.md`，检查 ServiceException 5 类型规范

## 权限三点一致性检查（如适用）

如 `{{config.permissions.backend_annotation}}` 已配置：

- [ ] 后端 Controller `{{config.permissions.backend_annotation}}("xxx:yyy")` 与
- [ ] 前端按钮 `{{config.permissions.frontend_directive}}="['xxx:yyy']"` 与
- [ ] DB `{{config.permissions.menu_table}}.{{config.permissions.perms_field}}`

**三点必须完全一致**。任一不一致 → Critical（前端按钮可见但调用 403 / 菜单授权了但前端无入口）。

## 菜单 / 路由幽灵检查（如适用）

如 `{{config.permissions.menu_table}}` 已配置（数据库驱动菜单系统如 RuoYi）：

```sql
-- 模板（按 db.type 调整语法），列出 menu_type='C' 的菜单 component 字段
SELECT menu_id, menu_name, component
FROM {{config.db.schema}}.{{config.permissions.menu_table}}
WHERE component IS NOT NULL AND menu_type = 'C';
```

→ 对每个 component，Glob 验证 `{{config.paths.vue_src}}{component}.{{config.stack.frontend_ext}}` 是否真实存在
→ 不存在 → 幽灵菜单（用户点击 404）→ Critical

## 输出格式

```markdown
## Quality Gate Report — {功能 / commit 范围}

### Critical ({N}) — 必须修复
- [文件:行] [类别] {问题描述} — 建议: {修复方法}

### Important ({N}) — 应当修复
- ...

### Minor ({N}) — 风格 / 优化建议
- ...

### Praise ({N}) — 做得好的地方
- ...

Verdict: passed | auto-fixing | blocked
```

## 与 Phase 集成

- Phase 06 implement 完成后自动触发（按 `config.patterns_enabled`）
- Phase 07 code-review 5 专家 agent（含质量审计）各加载本文件作为检查依据
- Phase 09 verify 触发 `权限三点 + 菜单幽灵`（如配置启用）
- Phase 10 merge-verify 全量再跑一次

## 自动修复策略

| 严重 | 行为 |
|------|------|
| Critical | auto-fix → 重编译 → 重检（最多 3 轮）|
| Important | auto-fix → 标记重 review |
| Minor | 记录不阻塞；累积 ≥3 同类问题升级为 Important |
| Praise | 记录到 `.dev-flow/learnings.md` 推广 |
