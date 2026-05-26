# 产物输出路径规范（强制）

> 通用规则 — 适用于所有使用 dev-flow 的项目。
> 约束所有 Skill / Command / Agent / 验证流程**产出的文件**应存放在何处。
> **禁止输出到项目根目录**，避免污染工作树。

## 路径分流表（强制）

| 产物类型 | 输出路径 | 示例 |
|---------|---------|------|
| E2E 截图 | `{{config.paths.screenshot_dir}}` | `ui-check-dashboard.png` |
| 代码审计/审查报告 | `{{config.paths.reports_dir}}` | `code-audit-report-*.md` |
| 计划审查报告 | `{{config.paths.reports_dir}}plans/reviews/` | `REVIEW_*.md` |
| 计划执行结果 | `{{config.paths.reports_dir}}plans/results/` | `RESULTS_*.tsv` |
| 设计文档 | `{{config.paths.plan_dir}}` | `YYYYMMDD_NN_xxx-design.md` |
| 计划流程状态 | `{{config.paths.plan_dir}}`（与计划同目录） | `YYYYMMDD_NN_xxx-flow-state.md` |
| 代码地图/统计 | `{{config.paths.codemaps_dir}}` | `CODEBASE_STATS.md` |
| 临时文件 | `.tmp/`（已 gitignore） | 中间查询结果、草稿 |
| 数据库备份 | 项目约定的备份目录 | `*.dump` |

## 工具具体约束

### 截图类

使用浏览器截图工具时**必须指定输出路径**到 `{{config.paths.screenshot_dir}}`，不使用默认路径。

### 临时查询输出

命令输出重定向统一放 `{{config.paths.reports_dir}}`，**禁止重定向到项目根目录**。

### Subagent 产生的中间文件

子任务产生的中间报告、JSON、CSV 等 → 放 `{{config.paths.reports_dir}}<task-name>/`。
临时草稿放 `.tmp/`（已 gitignore）。

## 反模式

| 禁止 | 正确做法 |
|------|---------|
| 截图丢在项目根 `screenshot-*.png` | 必须输出到 `{{config.paths.screenshot_dir}}` |
| 审查报告放 `{{config.paths.plan_dir}}` 根 | 放 `{{config.paths.reports_dir}}plans/reviews/` |
| 旧版备份与活跃计划混放 | 移到 `.history/` |
| 临时查询输出到根目录 | 必须 `{{config.paths.reports_dir}}` |
| 中间文件入库 | 放 `.tmp/`（已 gitignore） |

## 相关

- 文档命名与归档：`references/governance/doc-lifecycle.md`
- 完成证据三列法：`phases/_common.md §completion-evidence`
