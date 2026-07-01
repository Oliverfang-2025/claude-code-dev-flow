# CI/CD Gate Bridge（dev-flow 门禁接入 CI）

> 目标：把 dev-flow 的 G1~G7 门禁映射到可复跑的 CI 步骤。CI 只复现门禁，不改变 dev-flow 本地“不自动 push / 不自动 merge”的立场。

## 原则

- **桥接既有 CI**：GitHub Actions、GitLab CI、Gitee 流水线、Jenkins 都可以接入；dev-flow 不自研 runner。
- **脚本化优先**：能用命令验证的项必须在 CI 跑；需要人工判断的项在 PR checklist 中保留 evidence。
- **配置驱动**：项目通过 `.dev-flow/config.md` 和 CI 环境变量提供 build/test/db/browser 命令。
- **失败可复现**：CI 输出必须包含命令、日志片段、产物路径，便于本地复跑。

## G1~G7 CI 等价检查清单

| Gate | 本地语义 | CI 等价检查 | 自动化等级 |
|------|----------|-------------|------------|
| G1 任务覆盖 | 所有 Task Done、无越界、需求全实现 | PR 必须附 plan/flow-state；CI 输出 changed files；可选脚本比对 plan task id 与 diff | 半自动 |
| G2 编译+Lint+安全扫描 | backend_full + lint 0 error + 已配置安全工具通过 | 运行 `DEVFLOW_BACKEND_FULL`、`DEVFLOW_FRONTEND_LINT`、`DEVFLOW_SECURITY_GATE`、语言编译/单测 | 自动 |
| G3 设计一致 | 字段/API/权限三点对齐 | 运行 schema-preflight 可脚本部分；权限三点 grep/SQL；检查 design-template 必填章节 | 半自动 |
| G4 浏览器验证 | core path 通 + console 0 error | 运行 Playwright/Cypress headless；上传截图/trace/console log | 自动 |
| G5 E2E 覆盖 | P0/P1 100% | 运行 `DEVFLOW_E2E_CMD`，要求测试报告上传 | 自动 |
| G6 业务闭环 | 审计路径 + 用户动线 + 数据闭环 | 运行 verify checklist 中可脚本 SQL/API；人工确认业务 evidence | 半自动 |
| G7 数据完整性 | domain gates 注册 hard 时为硬门 | 按 `patterns/<domain>/gates.md` 运行审计、追溯、合规留档或链式 hash 检查；通用项目作为软门提示或跳过 | 条件自动 |

## 推荐 CI 环境变量

| 变量 | 用途 | 示例 |
|------|------|------|
| `DEVFLOW_BACKEND_FULL` | 后端构建/单测 | `mvn clean verify` |
| `DEVFLOW_FRONTEND_LINT` | 前端 lint/typecheck | `npm run lint && npm run typecheck` |
| `DEVFLOW_SECURITY_GATE` | 外部安全扫描桥接 | `python scripts/dev_flow_security_gate.py --config .dev-flow/config.md` |
| `DEVFLOW_SCHEMA_PREFLIGHT` | DB schema 检查脚本 | `bash scripts/schema-preflight.sh` |
| `DEVFLOW_QUALITY_GATE` | 项目质量门禁脚本 | `bash scripts/quality-gate.sh` |
| `DEVFLOW_BROWSER_VERIFY` | 浏览器核心路径 | `npx playwright test --project=chromium` |
| `DEVFLOW_E2E_CMD` | E2E 套件 | `npm run test:e2e` |
| `DEVFLOW_G7_DATA_INTEGRITY` | 领域数据完整性检查 | `bash scripts/g7-data-integrity.sh` |

未设置的变量应显示 `SKIP`，不应伪装为通过；项目可按风险逐步把 SKIP 收敛为硬门。

## dev-flow 自身 dogfooding

本仓库没有业务应用和数据库，因此 `.github/workflows/dev-flow-gates.yml` 跑 dev-flow 自身可脚本化部分：

1. Python 单元测试：`python -m unittest discover -s tests`
2. Python 编译：`py_compile scripts/dev_flow_state.py scripts/dev_flow_doctor.py scripts/dev_flow_security_gate.py`
3. Shell 语法：`bash -n scripts/*.sh hooks/pre-commit`
4. PowerShell 解析：`PSParser` 解析 `scripts/*.ps1`
5. doctor 最小配置：生成无占位 `.dev-flow/config.md`，设置 `core.hooksPath=hooks` 后运行 doctor
6. 版本 dry-run：`bash scripts/bump-version.sh --dry-run`
7. 编码完整性：扫描 U+FFFD

这些步骤对应 G2/G3 的脚本化子集，并证明门禁可以由 CI 复跑。G4~G7 在 dev-flow 自身仓库无业务运行时，只保留模板和文档检查；接入业务项目时通过上方环境变量启用。

## PR 接入建议

PR 描述至少包含：

- flow-id / preset
- 本地 G1~G7 evidence 摘要
- CI run 链接
- 跳过项及原因（例如无前端、无 DB、未启用对应 domain gate）
- G6/G7 人工 evidence 或风险接受说明

CI 失败时不得用 `--no-verify` 或跳过 workflow 合并；应修复或在 PR 中记录明确 waiver 和负责人。
