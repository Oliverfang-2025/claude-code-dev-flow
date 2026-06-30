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

### ✅ Format / 风格机械门禁

- [ ] 前端变更已执行 `{{config.build.frontend_format}}` 或项目等价 `prettier --check` / `eslint --format` 命令
- [ ] format evidence 与 lint/typecheck evidence 分开记录；不得用 lint 通过替代 format 通过
- [ ] 纯 format-only 变更需单独提交或在 commit 说明中明确，不得混入业务逻辑 diff

### ✅ 错误处理

- [ ] 业务异常用语义化类型（不是 `RuntimeException` / `Exception` 这种泛型）
- [ ] 错误信息面向业务人员可读（不直接 `e.getMessage()` 透传）
- [ ] 全局异常处理器覆盖未捕获异常 + 统一返回结构
- [ ] 异常日志保留原始异常对象/堆栈；禁止 catch 后只记字符串、返回空值或静默吞栈

### ✅ 安全

- [ ] 无硬编码密码 / API key / token
- [ ] 用户输入做 XSS 转义（前端 `v-html` 谨慎用）
- [ ] CSRF 防护按框架默认启用

### ✅ 可观测性

- [ ] 请求入口、异步任务、MQ 消费、定时任务必须生成或透传 `traceId`
- [ ] 结构化日志包含 `traceId`、业务对象 ID、操作人/租户（如适用）、结果、耗时、错误码
- [ ] Java/Spring 等后端使用 MDC / ThreadContext 注入 `traceId`，并在请求结束或线程复用前清理
- [ ] HTTP / gRPC / MQ / Webhook 外呼透传 `traceparent` 或 `X-Trace-Id`，缺失时生成新 trace
- [ ] 指标命名稳定、低基数，避免把用户 ID、订单号、完整 URL 当作 label
- [ ] 健康检查区分 liveness、readiness、dependency；依赖不可用时返回可定位原因

### ✅ 资源管理

- [ ] DB 连接 / 文件 / 流用 try-with-resources / `with` / `defer`
- [ ] 大集合处理避免一次性 load 全表

### ✅ 并发专项

- [ ] 状态流转、库存/余额/额度扣减使用 CAS、行锁、唯一约束或幂等键保护
- [ ] 多资源更新按稳定顺序加锁，避免死锁；死锁/锁等待重试次数有限且有日志
- [ ] 事务隔离级别与业务不变量匹配，不能无依据全局 Serializable 或完全依赖默认隔离级别
- [ ] `@Transactional` 方法内无 HTTP/RPC/gRPC/MQ 等远程调用、文件 IO、用户等待或长耗时报表
- [ ] Java 禁止直接使用 `Executors.newFixedThreadPool` / `newCachedThreadPool` / `newSingleThreadExecutor` / `newScheduledThreadPool`
- [ ] 线程池有有界队列、拒绝策略、线程名前缀和 active/queue/rejected 指标
- [ ] 单例 Service / Controller 无请求级共享可变字段；static mutable 集合必须有并发保护

### ✅ 缓存专项

- [ ] 缓存 key 包含租户/权限/数据域隔离信息，避免跨用户或跨客户串数据
- [ ] 防穿透：空值缓存、布隆过滤器或入口参数校验至少一种；禁止把系统异常缓存为空值
- [ ] 防雪崩：TTL 有随机抖动，缓存服务不可用时有限流、熔断、降级或陈旧值兜底
- [ ] 防击穿：热点 key 有互斥锁、逻辑过期、请求合并或预热策略
- [ ] 一致性：写路径遵守 DB commit 后删缓存；高并发场景说明延迟双删、版本号或主动失效策略
- [ ] 本地缓存有容量上限、TTL、失效策略和线程安全说明
- [ ] 缓存指标包含 hit/miss、load latency、eviction、stale served、lock wait 或等价观测项

### ✅ 数据库机械检查

- [ ] DDL 使用幂等写法：`CREATE TABLE IF NOT EXISTS`、`CREATE INDEX IF NOT EXISTS`、`DROP ... IF EXISTS` 或 migration 工具明确保证顺序
- [ ] `ALTER TABLE` 新增字段/约束有兼容性说明；破坏性 `[ALTER-TYPE]` / `[DROP]` 必须有 down.sql
- [ ] 枚举、状态、数值范围有 `CHECK` 约束或明确说明由应用/字典表约束
- [ ] 外键约束命名稳定，级联行为显式写明 `ON DELETE` / `ON UPDATE`，禁止隐式默认造成误删或孤儿数据
- [ ] 索引变更有 `[INDEX]` Manifest，包含索引名、字段顺序、WHERE 条件和覆盖查询场景
- [ ] 慢查询、复杂 JOIN、分页列表、批量更新附 `EXPLAIN` / `EXPLAIN ANALYZE` / `EXPLAIN QUERY PLAN` evidence
- [ ] 代码循环中不得逐条调用 mapper/repository 查询造成 N+1；需批量查询或 join
- [ ] 种子数据/菜单数据幂等：使用 `ON CONFLICT` / `MERGE` / `INSERT IGNORE` / `WHERE NOT EXISTS` 等等价策略

### ✅ 后端机械检查

- [ ] 受保护 Controller/route 必须有权限注解或中间件，权限字符串与菜单/前端按钮保持三点一致
- [ ] Controller 入参 DTO 有 `@Valid` / `@Validated` / schema validation；必填、长度、枚举、数值范围不只靠前端
- [ ] `@Transactional` 指定符合项目约定的 rollback 语义（如 Java checked exception 需 `rollbackFor = Exception.class`）
- [ ] API 请求/响应字段删除、重命名、类型变更必须有兼容策略；新增字段需默认值或可选语义
- [ ] MyBatis / ORM 禁止 `${}` 拼接用户输入；动态排序/字段名必须白名单
- [ ] 错误码、异常类型、返回结构与全局异常处理契约一致

### ✅ 单元测试覆盖

- [ ] 新增/修改的 Service / domain / use-case 核心方法有对应单测文件
- [ ] 每个核心方法至少覆盖 happy path 和 exception/boundary path
- [ ] 覆盖率报告已生成；核心 Service 方法行覆盖率默认 >= 60%（见 `verifiers/unit-coverage.md`）
- [ ] 无 `@Disabled` / `skip` / 注释失败测试来绕过门禁
- [ ] 单测 mock 外部 API/MQ/定时任务，核心业务断言不依赖真实外部服务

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

### Vue 3

如 `{{config.stack.frontend}} == vue3`：

→ Read `patterns/frontend/vue3.md`，检查 Composition API 状态建模、reactivity 解构、watch 竞态、组件 emits/props、Pinia / router 约束

### React

如 `{{config.stack.frontend}} == react`：

→ Read `patterns/frontend/react.md`，检查 Hooks dependency / cleanup、受控组件、请求取消、DTO 类型、列表 key 和 Context 重渲染

### Frontend TypeScript 硬门

如 `{{config.stack.frontend}}` 为 `vue3` / `react`，或 `{{config.stack.frontend_api_ext}}` / `{{config.stack.frontend_ext}}` 为 `.ts` / `.tsx`：

- [ ] 已执行 `{{config.build.frontend_typecheck}}` 或等价 `vue-tsc --noEmit` / `tsc --noEmit`
- [ ] typecheck 输出 0 error；不得用 `as any`、`// @ts-ignore`、跳过文件配置绕过核心 DTO / props 错误
- [ ] lint evidence 与 typecheck evidence 分开记录，不能用 lint 代替 typecheck

### RuoYi 错误处理

如 `{{config.stack.backend_framework}} == ruoyi`：

→ Read `patterns/backend/ruoyi-error.md`，检查 ServiceException 5 类型规范

### Backend 并发

如变更涉及状态流转、扣减、批处理、异步任务、线程池、MQ 消费或共享缓存：

→ Read `patterns/backend/concurrency.md`，检查事务隔离、锁顺序、线程池、共享可变状态和事务边界

### Backend 缓存

如变更涉及 Redis、本地缓存、查询结果缓存、字典缓存、CDN 或热点对象缓存：

→ Read `patterns/backend/caching.md`，检查穿透、雪崩、击穿、一致性、隔离和观测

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
