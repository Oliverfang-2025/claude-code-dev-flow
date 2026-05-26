# 文档状态机与归档规范

> 通用规则 — 适用于所有使用 dev-flow 的项目。
> 定义设计文档/计划文档的命名、状态生命周期和归档流程。

## 命名

```
{{config.paths.plan_dir}}/YYYYMMDD_NN_kebab-case-description.md
```

- `YYYYMMDD`：创建日期
- `NN`：当日序号（`01`、`02`...）
- `kebab-case-description`：功能简称

示例：`PLAN/20260526_01_user-auth.md`

> 自动生成的随机文件名必须重命名为规范格式。

## 文档状态

文档头必须含 Status 行：

```markdown
**Status**: `DRAFT` | `REVIEW` | `IMPLEMENTING` | `IMPLEMENTED` | `ARCHIVED`
```

| Status | 含义 |
|--------|------|
| DRAFT | 草稿，未评审 |
| REVIEW | 已形成可评审版本 |
| IMPLEMENTING | 编码落地中 |
| IMPLEMENTED | 代码已完成，等验证/采用 |
| ARCHIVED | 已完成/已替代/不再维护 |

## 目录结构

```
{{config.paths.plan_dir}}/
├── YYYYMMDD_NN_*.md          # 活跃计划（唯一允许放根目录的类型）
├── PRIORITIES.md             # 优先级总览（如适用）
├── Done/                     # 已完成（按季度分包）
│   ├── YYYY-Q1/
│   └── YYYY-Q2/
├── Backlog/                  # 暂缓
└── .history/                 # *.prev 旧版备份（gitignore）
```

## 文件类型分流

| 文件 | 路径 |
|------|------|
| 活跃计划 `YYYYMMDD_NN_*.md` | `{{config.paths.plan_dir}}` 根 |
| 已完成计划 | `{{config.paths.plan_dir}}Done/YYYY-QN/` |
| flow-state 文件 | 同计划同目录；计划归档时一同移走 |
| 旧版备份 `*.prev` | `{{config.paths.plan_dir}}.history/` |
| 审查报告 `REVIEW_*.md` | `{{config.paths.reports_dir}}plans/reviews/` |
| 执行结果 `RESULTS_*.tsv` | `{{config.paths.reports_dir}}plans/results/` |

## 归档流程

1. 文档 Status → `ARCHIVED`（或 `IMPLEMENTED` 后移入 Done）
2. 移到 `Done/YYYY-QN/`（flow-state 同步移动）
3. `.prev` 备份移到 `.history/`
4. 审查报告和执行结果移到 `{{config.paths.reports_dir}}plans/`

## 反模式

| 反模式 | 正确做法 |
|--------|---------|
| 已完成的计划留在根目录 | 移到 `Done/YYYY-QN/` |
| `.prev` 备份与活跃计划混放 | 移到 `.history/` |
| 随机文件名不重命名 | 遵循 `YYYYMMDD_NN_xxx.md` 格式 |
| 缺少 Status 行 | 文档头必须含 Status |

## 相关

- 产物路径规范：`references/governance/output-paths.md`
- 完成证据三列法：`phases/_common.md §completion-evidence`
