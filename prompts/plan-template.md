# {功能名称} 实施计划

> 关联设计文档: {design-doc path}
> Status: draft
> Date: {日期}

## 目标
<!-- 一句话目标 -->

## 架构概览
<!-- 技术选型、核心依赖 -->

## Global Constraints（全局约束，全任务 verbatim 下传）
<!-- 精确值逐字列出（不是描述）：表名/列名/枚举值/端口/错误码/魔法数字。
     实现者只看得到自己任务的上下文——这里就是精确值到达每个任务的唯一通道。 -->
- 表名: `<table>`（schema `{{config.db.schema}}`）
- 状态枚举: `<如 PENDING_IQC / PASS / FAIL——逐字>`
- 关键口径: `<如 数量单位=颗（整数）；金额=分（BigDecimal, scale=2）>`
- <其他精确值...>

## 任务清单

> 每个 Task 粒度 2-5 分钟。涉及文件按 `{{config.paths.*}}` 前缀展开。
> 任务右尺寸判据：一个任务 = 配得起自己一轮测试和一个 code-review 关卡的最小单元。
> 每任务必填 **Interfaces 块**（Consumes/Produces 精确签名）——跨任务契约靠它传递，不靠自然语言。

### Task 1: DDL & 基础数据 (P0)
- **文件**: `{{config.paths.ddl_dir}}{YYYYMMDD}_NN_create_<table>.sql`
- [ ] 创建表 {table1} — 含索引/FK
- [ ] 种子数据 INSERT — 幂等（ON CONFLICT / ON DUPLICATE KEY）
- [ ] DB 验证：`information_schema` 确认列存在

### Task 2: Domain 实体 (P0)
- **文件**: `{{config.paths.backend_src}}domain/<Class>.{{config.stack.language_ext}}`
- **Interfaces**:
  - Consumes: Task 1 的 `<table>` 列（逐列列出，类型注明）
  - Produces: `public class <Class>` 字段集 `<field:type, ...>` — Task 3/5/6 按此签名映射与调用
- [ ] 字段对齐 DB 列 — 类型正确（BigDecimal/Date）
- [ ] `toString()` 同步所有字段

### Task 3: ORM 映射 (P0，仅当 stack.orm == mybatis)
- **文件**: `{{config.paths.orm_mapping}}<Class>Mapper.xml`
- [ ] 6 步规范（resultMap / baseColumns / insert / update / selectById / selectList）
- [ ] INSERT keyColumn 正确

### Task 4: Mapper 接口 (P0)
- **文件**: `{{config.paths.backend_src}}mapper/<Class>Mapper.{{config.stack.language_ext}}`
- [ ] 方法签名与 XML id 对齐

### Task 5: Service 接口 (P0)
- **文件**: `{{config.paths.backend_src}}service/I<Class>Service.{{config.stack.language_ext}}`
- [ ] 业务方法签名完整

### Task 6: Service 实现 (P0)
- **文件**: `{{config.paths.backend_src}}service/impl/<Class>ServiceImpl.{{config.stack.language_ext}}`
- [ ] `@Transactional(rollbackFor = Exception.class)`
- [ ] 业务异常用 `ServiceException`
- [ ] 跨模块调用走 Event 解耦

### Task 7: Controller (P0)
- **文件**: `{{config.paths.backend_src}}controller/<Class>Controller.{{config.stack.language_ext}}`
- [ ] RESTful 路径 + 权限注解（与菜单 SQL perms 一致）
- [ ] 入参用 VO，不用 Domain 直接接收 POST
- [ ] 列表用 `startPage()` + `getDataTable()`
- [ ] 增删改加 `@Log` 注解

### Task 8: 菜单/权限 SQL (P0)
- **文件**: `{{config.paths.ddl_dir}}{YYYYMMDD}_NN_menu_<module>.sql`
- [ ] INSERT `{{config.permissions.menu_table}}`
- [ ] INSERT `{{config.permissions.role_menu_table}}`（非 admin 用户可见）
- [ ] 幂等（ON CONFLICT / ON DUPLICATE KEY）

### Task 9: 前端 API 文件 (P0)
- **文件**: `{{config.paths.frontend_api}}<module>.{{config.stack.frontend_api_ext}}`
- [ ] 5 个标准方法：list / getOne / add / update / del
- [ ] 路径与 Controller `@RequestMapping` 对齐
- [ ] GET 用 query / POST 用 body / PUT 用 body / DELETE 用 path

### Task 10: Vue 列表页 (P0)
- **文件**: `{{config.paths.frontend_src}}<module>/index.{{config.stack.frontend_ext}}`
- [ ] 查询条件 + 表格 + 弹窗
- [ ] 弹窗 `<el-dialog>` + `:visible.sync`，关闭时 `reset()`
- [ ] 权限指令 `{{config.permissions.frontend_directive}}` 与菜单 SQL 一致

### Task 11: Vue 弹窗组件 (P1)
- **文件**: `{{config.paths.frontend_src}}<module>/components/EditDialog.{{config.stack.frontend_ext}}`
- [ ] 表单校验规则完整
- [ ] 提交成功后 `$emit('done')` + 关闭弹窗

### Task 12: 路由配置 (P1)
- **文件**: `{{config.paths.frontend_router}}*.{{config.stack.frontend_api_ext}}`
- [ ] 路由路径与菜单 SQL `path` 一致

### Task 13: 集成联动 (P1)
- [ ] 修改 {existing-file} 接入新功能 — 涉及文件: ...
- [ ] ...

### Task 14: E2E 测试脚本 (P1)
- **文件**: `{{config.paths.e2e_dir}}{module}.{{config.stack.test_ext}}`
- [ ] P0 核心流程用例
- [ ] P1 重要辅助流程用例

## 依赖关系
DDL → Domain → Mapper → Service → Controller → 菜单 SQL → 前端 API → Vue 列表 → Vue 弹窗 → 路由 → 集成 → E2E

## 验证方式
- 编译: `{{config.build.backend_full}}`
- DB 验证: 执行 DDL + 种子数据（命令前缀 `{{config.build.ddl_run}}`）
- 前端 lint: `npm run lint --fix`
- E2E: 执行测试计划
