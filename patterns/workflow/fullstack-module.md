# Fullstack New Module — 11 文件标准序列

> 启用条件：业务模块新建 CRUD 页面。来源：复刻自 OSAT-X `fullstack-new-module`。
> 文件路径全部来自 `{{config.paths.*}}`。

## 11 文件创建顺序

| # | 文件 | 路径模板 | 备注 |
|---|------|---------|------|
| 1 | DDL 建表脚本 | `{{config.paths.ddl_dir}}{YYYYMMDD}_NN_create_<table>.sql` | 含索引 / FK / 种子数据 |
| 2 | Domain 实体 | `{{config.paths.backend_src}}domain/<Class>.{{config.stack.language_ext}}` | 字段对齐 DB 列 |
| 3 | ORM 映射 | `{{config.paths.orm_mapping}}<Class>Mapper.xml` | 6 步规范（resultMap/baseColumns/insert/update/selectById/selectList） |
| 4 | Mapper 接口 | `{{config.paths.backend_src}}mapper/<Class>Mapper.{{config.stack.language_ext}}` | 方法名与 XML id 对齐 |
| 5 | Service 接口 | `{{config.paths.backend_src}}service/I<Class>Service.{{config.stack.language_ext}}` | 业务方法签名 |
| 6 | Service 实现 | `{{config.paths.backend_src}}service/impl/<Class>ServiceImpl.{{config.stack.language_ext}}` | `@Transactional` + 业务逻辑 |
| 7 | Controller | `{{config.paths.backend_src}}controller/<Class>Controller.{{config.stack.language_ext}}` | RESTful 路径 + 权限注解 |
| 8 | 菜单/权限 SQL | `{{config.paths.ddl_dir}}{YYYYMMDD}_NN_menu_<module>.sql` | INSERT `{{config.permissions.menu_table}}` + `{{config.permissions.role_menu_table}}` |
| 9 | 前端 API | `{{config.paths.frontend_api}}<module>.{{config.stack.frontend_api_ext}}` | listX / getX / addX / updateX / delX |
| 10 | Vue 列表页 | `{{config.paths.frontend_src}}<module>/index.{{config.stack.frontend_ext}}` | 含查询条件 + 表格 + 弹窗 |
| 11 | Vue 弹窗组件 | `{{config.paths.frontend_src}}<module>/components/EditDialog.{{config.stack.frontend_ext}}` | 抽离便于复用 |

## 创建顺序原则

```
DDL → Domain → ORM 映射 → Mapper 接口 → Service 接口 → Service 实现 → Controller
                                                                            ↓
                  菜单 SQL ←  前端 API ← Vue 列表 ← Vue 弹窗 ← 路由配置 ← Controller 真实可用
```

每完成一段，跑 `verifiers/build.md` 验证编译通过再继续下一段。

## 各文件关键检查点

### Domain
- 字段类型对齐 DB（`BigDecimal` 不用 `double`，`Date` 不用 `LocalDateTime`）
- 主键字段加 `@TableId` / `@Id`（按 ORM）
- `toString()` 同步字段

### Mapper XML（如 mybatis）
- 6 步全齐（见 `patterns/orm/mybatis.md`）
- INSERT keyColumn = DB 主键列名
- BaseColumnList 复用

### Service Impl
- `@Transactional(rollbackFor = Exception.class)` 完整
- 业务异常用 `ServiceException`（见 `patterns/backend/ruoyi-error.md`）
- 跨模块调用走 `@TransactionalEventListener` 解耦

### Controller
- 列表用 `@GetMapping("/list")` + `startPage()` + `getDataTable()`
- 增删改加 `@Log(title=..., businessType=...)`
- 权限注解与菜单 SQL `perms` 一致
- 入参用 VO（不直接用 Domain 接收 POST）

### 菜单 SQL（重要）
- INSERT `{{config.permissions.menu_table}}` 同时 INSERT `{{config.permissions.role_menu_table}}`
- 否则非 admin 用户访问页面 404
- 用 `ON CONFLICT DO UPDATE`（postgres）/ `ON DUPLICATE KEY UPDATE`（mysql）保证幂等

### 前端 API
- 5 个标准方法：list / getOne / add / update / del
- 路径与 Controller `@RequestMapping` 完全对齐
- GET 用 query / POST 用 body / PUT 用 body / DELETE 用 path

### Vue 列表页
- 用项目标准组件（如 `SmartSearchPanel` / `IndustrialTable`）
- 弹窗用 `<el-dialog>` + `:visible.sync`
- 关闭时 `this.reset()`

## 验证 Gate

- [ ] DB 三件套对齐（schema-preflight）
- [ ] 后端编译通过（build verifier）
- [ ] 前端 lint 通过
- [ ] 启动后端 + 前端，列表页能加载，新建 / 编辑 / 删除可运行
- [ ] 权限三点一致（菜单 SQL = 后端注解 = 前端指令）
