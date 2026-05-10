---
owner: "mes-team"
source: "claude-code-dev-flow"
name: "dev-flow"
description: "Use when user starts a non-trivial development task (new module, refactor, multi-file change) and wants orchestrated workflow from design to commit. Routes by complexity: quick (S, 1-3 files) / standard (M, 4-15 files) / full (L, 16+ files). Triggers: '/dev-flow', '/dev-flow:*', 'orchestrated dev workflow', '从设计开始', '完整流程'. Skip for: single-line fixes, doc-only changes, exploration questions."
version: "1.2.0"
---

# Dev-Flow: 通用开发全流程编排

> 使用 `/dev-flow:{phase}` 触发对应阶段。13 个 phase，通过 flow-state 文件追踪进度。
> dev-flow v1.2 起为通用插件：项目通过 `.dev-flow/config.md` 注入差异，本体不绑定具体技术栈。

## 项目配置加载（启动时第一步）

任何 `/dev-flow:*` 命令触发时，**第一步必须**：

1. `Read .dev-flow/config.md`（项目根目录）
2. 解析 frontmatter（YAML）为变量字典 `config`
3. 后续 Read phase / prompt 文件时，遇 `{{config.path.to.value}}` 占位符 → 用 config 替换
4. 缓存解析结果，整个会话期内有效

### 配置缺失处理

| 情况 | 行为 |
|------|------|
| `.dev-flow/config.md` 不存在 | 引导用户复制 `.dev-flow.config.example.md` 修改 |
| 必填字段缺失（project / stack / build / paths）| 列出缺失字段 → AskUserQuestion |
| 占位符引用未定义字段 | 警告 + 用 `<MISSING:foo.bar>` 替换继续 |

完整 schema 见同目录 `.dev-flow.config.example.md`（230 行示例）。

## 三档预设路由

| 预设 | 适用 | 跑哪些 Phase | 入口 |
|------|------|------------|------|
| **quick** | S：1-3 文件 / 已知模式 | 06 → 07 → 10 | `/dev-flow:quick` |
| **standard** | M：4-15 文件 / 1-2 模块 | 01 → 04 → 05 → 06 → 07 → 08 → 08b → 09 → 10 | `/dev-flow:standard` |
| **full** | L：16+ 文件 / 3+ 模块 | 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 08b → 09 → 10 | `/dev-flow:full` |

不确定时倾向 standard；quick 范围超限（>3 文件）→ 切 standard。

## 阶段速查

| # | 命令 | 做什么 | 独立可用 |
|---|------|--------|---------|
| 01 | `/dev-flow:design` | 交互式需求梳理 → 13 章设计文档 | 新任务起点 |
| 02 | `/dev-flow:review` | 4 专家并行评审设计文档 | 需 01 |
| 03 | `/dev-flow:test-doc` | 设计文档 → 测试用例 + 幂等数据 SQL | 需 02 |
| 04 | `/dev-flow:plan` | 防幻觉核实 + 任务级实施计划 | 需 03 |
| 05 | `/dev-flow:worktree` | 隔离 git worktree + 环境初始化 | 需 04 |
| 06 | `/dev-flow:implement` | 按计划执行代码修改，模块级编译验证 | 需 05 |
| 07 | `/dev-flow:code-review` | 4 专家并行审 git diff，Critical 自动修复 | **任意阶段触发** |
| 08 | `/dev-flow:e2e` | 测试文档 → Playwright → 执行 → 报告 | 需 07 |
| 08b | `/dev-flow:verify` | 业务闭环验证（审计/动线/对齐/数据） | 需 08 |
| 09 | `/dev-flow:merge-verify` | 合并回主工作区 + 1 轮 review/E2E | 需 08b |
| 10 | `/dev-flow:commit` | 原子提交拆分（不 push）| 需 09 |
| 11 | `/dev-flow:update` | 检查 + 安装 dev-flow 更新 | 独立 |
| 12 | `/dev-flow:submit-learnings` | learning 数据提交 PR | Phase 10 后可选 |

## 内置能力库（Phase C 复刻自项目级 skill）

dev-flow 不依赖外部项目级 skill，所有能力内嵌：

| 类别 | 路径 | 内容 |
|------|------|------|
| Verifiers（主动验证）| `verifiers/` | build / quality-gate / schema-preflight / e2e |
| Patterns（按 stack 启用）| `patterns/` | orm/mybatis · frontend/vue2-element · backend/ruoyi-error · language/jdk8-compat · workflow/{fullstack-module,coding-standards} |
| Helpers（工具）| `helpers/` | module-nav · db-query · e2e-playwright-patterns |

按 `{{config.stack.*}}` + `{{config.patterns_enabled}}` 启用对应内容。

## 执行流程

1. **加载项目配置** — `Read .dev-flow/config.md` → 缓存 config（见上方）
2. **解析参数** — 提取阶段名（第一个冒号后的词）和剩余参数
3. **无参检测** — 没有阶段名 → 执行「无参调用行为」
4. **查找/创建 flow-state**：
   - 扫描 `{{config.paths.plan_dir}}*-flow-state.md`
   - 找到未完成 → 继续；design 阶段且无活跃 → 创建新；其他阶段且找不到 → 提示先 `/dev-flow:design`
5. **前置检查** — 验证前置阶段 = `completed`（code-review 除外）
6. **加载 phase 文件** — Read `phases/{NN}-{phase}.md`，按指令执行；占位符替换
7. **加载 prompt 模板** — 按 phase 需要 Read `prompts/*`（同样替换占位符）
8. **执行阶段任务** — 严格按 phase 文件步骤
9. **更新 flow-state** — 完成时调用 `phases/_common.md §update-flow-state`
10. **提示下一步** — 输出本阶段完成 + 下一步建议命令

## 无参调用行为

用户输入 `/dev-flow` 不带阶段参数时：

1. **扫描活跃 flow-state**：`Glob {{config.paths.plan_dir}}*-flow-state.md`
2. 有活跃 flow-state → 输出进度概览（已完成 / 进行中 / 待办 phase）
3. 无活跃 → 输出可用操作清单
4. **询问用户意图**：`AskUserQuestion`

## flow-state 文件命名

格式：`{{config.paths.plan_dir}}YYYYMMDD_NN_xxx-flow-state.md`
- `YYYYMMDD`：创建日期
- `NN`：当日序号
- `xxx`：功能简称

## 特殊规则

- `/dev-flow:code-review` 任意阶段触发，不要求前置
- `/dev-flow:design` 总是创建新 flow-state（新任务）
- 阶段依赖不满足 → 提示先做缺失阶段
- 用户坚持跳过 → 标记 skipped 后继续

## 详细规则索引（按需 Read）

| 主题 | 路径 |
|------|------|
| 无人值守模式 / 质量门控 / 错误处理 | `references/auto-mode.md` |
| 学习数据 / 度量 / PR 提交流程 | `references/learning-pipeline.md` |
| Phase 共享步骤（load-learning / capture / update-state / Gate） | `phases/_common.md` |
| 配置文件完整 schema | `.dev-flow.config.example.md` |
| 重构记录 / 71 处占位符对照表 | `REFACTOR_NOTES.md`（仅本仓库；分发时可选删除）|

## 上游 Skill 依赖（可选增强，不强制）

如下 plugin skill 可用时，dev-flow 自动委托对应能力（不可用时降级为本地实现）：

- `superpowers:verification-before-completion` — phase Gate 验证
- `superpowers:writing-plans` — phase 04 plan 起草
- `superpowers:requesting-code-review` — phase 02/07/09 评审调度
- `superpowers:using-git-worktrees` — phase 05 worktree 创建
- `superpowers:systematic-debugging` — 错误兜底
- `codex:rescue` — 阻塞 ≥3 轮兜底

## 版本

当前：1.2.0（2026-05-10 通用化重构）
- v1.0.0 → v1.1.0：phase 自包含化（解外部 skill 调用）
- v1.1.0 → v1.2.0：通用插件化（71 处硬编码 → 占位符；13 个 L1 skill 复刻；harness 标准化）

安装路径：`.claude/skills/dev-flow/`
