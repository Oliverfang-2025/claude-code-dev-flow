# {功能名称} 实施计划

> 关联设计文档: {design-doc path}
> Status: draft
> Date: {日期}

## 目标
<!-- 一句话目标 -->

## 架构概览
<!-- 技术选型、核心依赖 -->

## 任务清单

### Phase 1: DDL & 基础数据 (P0)
- [ ] 创建表 {table1} — 涉及文件: `{{config.paths.ddl_dir}}xxx.sql`
- [ ] ...

### Phase 2: 后端核心 (P0)
> 文件路径来自 `{{config.paths.java_src}}`，扩展名按 `{{config.stack.language_ext}}`

- [ ] 创建 Domain: {ClassName} — `{{config.paths.java_src}}domain/...`
- [ ] 创建 ORM 映射 — `{{config.paths.java_mapper_xml}}...`（仅当 stack.orm = mybatis）
- [ ] 创建 Mapper 接口 — `{{config.paths.java_src}}mapper/...`
- [ ] 创建 Service 接口 — `{{config.paths.java_src}}service/...`
- [ ] 创建 Service 实现 — `{{config.paths.java_src}}service/impl/...`
- [ ] 创建 Controller — `{{config.paths.java_src}}controller/...`

### Phase 3: 前端页面 (P0)
> 文件路径来自 `{{config.paths.vue_src}}` / `{{config.paths.vue_api}}` / `{{config.paths.vue_router}}`，扩展名按 `{{config.stack.frontend_ext}}` / `{{config.stack.frontend_api_ext}}`

- [ ] 创建 API 文件 — `{{config.paths.vue_api}}...`
- [ ] 创建列表页 — `{{config.paths.vue_src}}...`
- [ ] 创建弹窗组件 — `{{config.paths.vue_src}}...`
- [ ] 配置路由 — `{{config.paths.vue_router}}...`

### Phase 4: 集成联动 (P1)
- [ ] 修改 {existing-file} 接入新功能 — 涉及文件: ...
- [ ] ...

### Phase 5: E2E 测试 (P1)
- [ ] 编写 E2E 测试脚本 — `{{config.paths.e2e_dir}}{module}.{{config.stack.test_ext}}`

## 依赖关系
DDL → Domain → Mapper → Service → Controller → 前端

## 验证方式
- 编译: `{{config.build.backend_full}}`
- DB 验证: 执行 DDL + 种子数据（命令前缀 `{{config.build.ddl_run}}`）
- E2E: 执行测试计划
