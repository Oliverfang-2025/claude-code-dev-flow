# v2 → v3 迁移指南

> v3.0.0 是「完整工程开发整套 skill」版本：新增执行保障层（gates）、需求池模块（requirements pool）、通用化配置。
> 本指南只覆盖 **BREAKING / 行为变化**；新增能力见 README。

## 1. `paths.*` 字段更名（BREAKING）

字段从 Java/Vue 专属命名改为栈无关命名，语义不变：

| v2 字段 | v3 字段 |
|---------|---------|
| `paths.java_src` | `paths.backend_src` |
| `paths.java_mapper_xml` | `paths.orm_mapping` |
| `paths.vue_src` | `paths.frontend_src` |
| `paths.vue_api` | `paths.frontend_api` |
| `paths.vue_router` | `paths.frontend_router` |

**迁移**：编辑 `.dev-flow/config.md` 的 `paths:` 段，替换以上 5 个键名即可。值不变。
dev-flow 引用这些字段的 phases/patterns/verifiers 文档已同步更名，无需项目侧改动。

## 2. 配置示例默认值中性化

`.dev-flow.config.example.md` 默认值从单一项目形态改为中性示例：

- `stack.backend_framework` 默认 `spring-boot`（`ruoyi` 仍在枚举中）
- 端口默认 `backend_port: 8080` / `frontend_port: 8081`（原 8900/80）
- 数据库示例 `schema: app_db`（原内部代号）
- `commit.push_target_pattern` 不再有默认值；需要固定集成分支的项目自行配置

**迁移**：无操作。已有项目的 config.md 不受影响（doctor 只校验必填键与占位值）。

## 3. `permissions.*` / `project_rules.*` 占位符化

以下文档不再硬编码项目专属值，统一引用配置占位符（未配置时按文档 fallback 行为）：

- `phases/10-verify.md` 权限三点一致 → `{{config.permissions.backend_annotation}}` / `{{config.permissions.frontend_directive}}`
- `prompts/plan-template.md` 权限指令 → `{{config.permissions.frontend_directive}}`
- `phases/04-plan.md` / `phases/06-implement.md` Required Reading → `{{config.project_rules.*}}`（与其他 phase 一致；未配置时读框架 fallback）

**迁移**：无操作。若你的项目此前依赖硬编码路径 `.claude/rules/agent-strategy.md` 等，请在 config.md 的 `project_rules:` 段显式配置。

## 4. 新增可选模块（默认关闭，零侵入）

- `gates:` —— 执行保障层（编辑期 hooks、checker 目录、verify-change 内核、push 门禁）。见 README「执行保障层」。
- `requirements_pool: true` —— 需求池模块（REQ 池 + to-spec + 对账）。见 `modules/requirements/README.md`。

两项默认关闭；不配置时 dev-flow 行为与 v2 一致。

## 5. E2E api-chain 模板 mysql 分支修复

`dbQuery()` 的 mysql 分支凭据改为 `MYSQL_DEFAULTS_FILE` 环境变量或 `~/.my.cnf`（原先的 `<credentials_file>` 占位符会生成无效命令）。使用 mysql 的项目请确保二者之一存在。
