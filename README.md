# Claude Code Dev-Flow

> **通用开发全流程编排器**：把需求澄清、设计、计划、实现、验证、review、commit 串成可追踪的 13 phase 工作流。

dev-flow 通过项目根目录的 `.dev-flow/config.md` 注入技术栈、构建命令、路径和可选 pattern；核心目标是让 AI 改代码时始终有设计依据、验证证据和原子提交边界。

[![Version](https://img.shields.io/badge/version-3.2.0-blue.svg)](package.json)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Source](https://img.shields.io/badge/gitee-claude--code--dev--flow-orange.svg)](https://gitee.com/oneHealer/claude-code-dev-flow)  [![CI](https://github.com/Oliverfang-2025/claude-code-dev-flow/actions/workflows/dev-flow-gates.yml/badge.svg)](https://github.com/Oliverfang-2025/claude-code-dev-flow/actions/workflows/dev-flow-gates.yml)

## 3 步跑通

### 1. 安装插件

Claude Code:

```text
/plugin add-marketplace git https://gitee.com/oneHealer/claude-code-dev-flow.git
/plugin install dev-flow@onehealer-dev-flow
```

Codex CLI / App:

```bash
codex plugin marketplace add https://gitee.com/oneHealer/claude-code-dev-flow.git --ref main
codex plugin add dev-flow@onehealer-dev-flow
```

其他平台和手动安装见 [安装矩阵](#安装矩阵)。

### 2. 写最小配置并体检

Bash / macOS / Linux / Git Bash:

```bash
mkdir -p .dev-flow PLAN
cp .claude/skills/dev-flow/.dev-flow/minimal-python.md .dev-flow/config.md
$EDITOR .dev-flow/config.md
bash .claude/skills/dev-flow/scripts/doctor.sh
```

PowerShell:

```powershell
New-Item -ItemType Directory -Force -Path .dev-flow, PLAN | Out-Null
Copy-Item .claude\skills\dev-flow\.dev-flow\minimal-python.md .dev-flow\config.md
notepad .dev-flow\config.md
& .\.claude\skills\dev-flow\scripts\doctor.ps1
```

可选模板：`.dev-flow/minimal-java.md`、`.dev-flow/minimal-python.md`、`.dev-flow/minimal-node.md`。填写说明见 [配置向导](references/config-wizard.md)。

### 3. 先看进度，再跑 quick

```text
/dev-flow
/dev-flow:quick 给当前服务加一个 GET /hello 接口，返回 {"message":"hello dev-flow"}，并补一个单元测试。
```

`/dev-flow` 无参数会显示活跃流程、可用入口和当前进度。`quick` 是轻量编排：仍会创建 design、plan、worktree、flow-state，并执行实现、review、commit，不是一命令直改代码。完整示例见 [5 分钟 quickstart](docs/quickstart/hello-api-quick.md)。

## 什么时候收益最大

| 项目场景 | 预期收益 | 使用建议 |
|---------|----------|----------|
| CRUD / 配置 / 报表 / 审批 | 高 | 用 `quick` 或 `standard`，重点吃设计、测试和门控红利 |
| 跨前后端中等模块 | 中高 | 用 `standard`，开启前后端、DB、E2E pattern |
| 共享组件 / 工具脚本 / 小修复 | 中 | 用 `quick`，保持任务边界小 |
| 实时协议 / 算法内核 / 强领域决策 | 有限 | dev-flow 只做工程流程辅助，核心方案需专项设计 |

行业扩展边界和附加规则见 [references/industry-osat.md](references/industry-osat.md)；新增行业包遵循 [references/industry-plugin-guide.md](references/industry-plugin-guide.md)。

## 技术栈 × Pattern 覆盖矩阵

| 技术栈 / 场景 | 内置 pattern / verifier | 解决的问题 |
|---------------|--------------------------|------------|
| Java / JDK 8 | `patterns/language/jdk8-compat.md` | 禁用 JDK 9+ API、避免线上运行时不兼容 |
| MyBatis | `patterns/orm/mybatis.md` + `verifiers/schema-preflight.md` | XML / Domain / DB 字段三件套对齐 |
| RuoYi / Spring Boot | `patterns/backend/ruoyi-error.md`、`patterns/backend/transaction.md` | ServiceException、事务传播、隔离级别 |
| 通用后端 | `patterns/backend/messaging.md`、`patterns/backend/idempotency.md`、`patterns/backend/concurrency.md`、`patterns/backend/caching.md`、`patterns/backend/resilience.md`、`patterns/backend/api-contract.md` | 消息、幂等、并发、缓存、限流熔降、API 契约专项风险 |
| 数据库演进 | `patterns/db/migration.md`、`patterns/db/online-migration.md`、`patterns/db/schema-evolution.md`、`patterns/db/data-backfill-verify.md`、`references/governance/db-backup-restore.md` | 迁移版本、在线 DDL、前向兼容、回填对账和备份恢复 |
| 审计与删除 | `patterns/db/audit-fields.md`、`patterns/db/soft-delete.md` | 审计字段、逻辑删除、索引约束 |
| Vue 2 + Element UI | `patterns/frontend/vue2-element.md` | 表单校验、弹窗、表格分页常见坑 |
| Vue 3 / React | `patterns/frontend/vue3.md`、`patterns/frontend/react.md` | Composition API、Hooks、受控表单、TS 类型门禁 |
| 大列表 / 大表格 | `patterns/frontend/virtual-scroll.md`、`patterns/backend/large-table.md` | 虚拟滚动、分页、查询性能 |
| 全栈 CRUD | `patterns/workflow/fullstack-module.md` | 后端、前端、路由、权限、测试的标准序列 |
| 质量门控 | `verifiers/build.md`、`quality-gate.md`、`unit-coverage.md`、`security-gate.md`、`frontend-audit.md` | 编译、Lint、单测覆盖、安全扫描、前端审计、业务闭环 |

## 常用入口

```text
/dev-flow:quick <需求>      # S 级轻量流程
/dev-flow:standard <需求>   # M 级完整主流程
/dev-flow:full <需求>       # L 级全量专家审查，确认 design 后无人值守

/dev-flow:design <需求>     # 单独产出设计
/dev-flow:code-review       # 任意时刻审 git diff
/dev-flow:e2e               # 运行 E2E 编排
/dev-flow:commit            # 原子提交，不 push
/dev-flow:deploy           # 部署发布编排（可选，config.deploy.enabled）
/dev-flow:arch-scan        # 架构体检与重构立项（只读，产出报告）
```

新手建议先跑通 `quick`，再升级到 `standard`。`full` 会启用完整 Iron Law，适合已经跑通配置和验证链路后的大改动。

## 质量门控速记

| Gate | 类型 | 含义 |
|------|------|------|
| G1 | 硬门 | 任务覆盖：全部 Task Done、无越界、需求全实现 |
| G2 | 硬门 | 编译 + Lint：构建命令 0 error，lint 0 error |
| G3 | 硬门 | 设计一致性：字段、API、权限与设计文档对齐 |
| G4 | 硬门 | 浏览器验证：核心路径可用，console 0 error |
| G5 | 硬门 | E2E 覆盖：P0/P1 用例按策略通过 |
| G6 | 软门 | 业务闭环：审计路径、用户动线、前后端和数据闭环 |
| G7 | 条件硬门 | 数据完整性：项目配置启用时检查审计、删除、约束、回滚和证据 |

完整规则见 [references/auto-mode.md](references/auto-mode.md)，术语解释见 [references/glossary.md](references/glossary.md)。

## 执行保障层（可选，默认关闭）

`gates` 是工具层强制门禁，与 13-phase 的提示词自律互补：流程管方向，门禁管底线。
来源为 OSAT-X 主仓四层门禁体系的泛化移植：

| 层 | 时机 | 组件 | 失败行为 |
|----|------|------|---------|
| L1 编辑期 | PreToolUse（Edit/Write/Bash） | `scripts/gates/hook-dispatcher.cjs` | deny 该次调用 |
| L2 静态检查 | 手动/内核调度 | `scripts/gates/checkers/`（6 个内置） | FAIL 退出码 1 |
| L3 验证内核 | commit/delivery/push 前 | `verify-change.cjs --profile dev\|commit\|delivery\|push` | FAIL 退出码 1 |
| L4 推送 | git push | `push-verified.sh` + `hooks/pre-push` | 阻断直推受保护分支 |

```bash
# 安装时一并注册
bash <(curl -s https://gitee.com/oneHealer/claude-code-dev-flow/raw/main/scripts/install.sh) --with-gates
# 已安装项目补装
bash .claude/skills/dev-flow/scripts/install.sh --with-gates
```

**多平台边界（诚实声明）**：gates 的工具层拦截（hook-dispatcher 编辑期拦截、SessionStart 重注入）当前为 **Claude Code hooks 协议**；Codex/Cursor/Gemini/Copilot 平台上 13-phase 文档路由与脚本型门禁（checker / verify-change / push-verified，均为 Node/Python CLI）**全部可用**，仅"编辑期实时拦截"与"会话注入"两点降级为无。装在非 Claude Code 平台时 doctor 会对 edit_hooks 给出降级提示。

内置 checker：`sensitive-output`（凭据）、`integration-hygiene`（默认套件禁真实外部端点）、`worktree-ownership`（保护分支直改）、`governance-link`（文档死链）、`config-drift`（配置健康）、`evidence-report`（完成报告证据表）。完整说明与配置见 [references/gates.md](references/gates.md)。

## 需求池模块（可选，默认关闭）

跨 flow 的需求/AC 追溯，泛化自 OSAT-X 主仓统一需求池 v2：REQ 条目（EPIC/FEATURE/TASK/BUG）、
规格状态与交付状态双轨独立、STATUS 追加式事件日志、原子 ID 分配（目录锁）、看板镜像对账。

```bash
# 初始化池（项目根，幂等）
bash .claude/skills/dev-flow/modules/requirements/init-pool.sh
# config.md 开启：requirements_pool: true
# 入池 / 对账
bash .claude/skills/dev-flow/modules/requirements/new-requirement.sh "标题" FEATURE P1
node  .claude/skills/dev-flow/modules/requirements/check-pool.cjs
```

- `/dev-flow:to-spec`：需求入池发布器（agent 只能写 AC 建议，正式 AC 人工确认后逐字代录）
- phase 01 design 从池拾取 READY 条目，AC 只读自 PRD「验收标准（已确认）」章节
- phase 11 commit 输出 STATUS 回写建议（交付状态流转由人工确认登记）

## 进阶索引

| 主题 | 文件 |
|------|------|
| 13 phase 流程、断点续跑、门控细节 | [references/auto-mode.md](references/auto-mode.md) |
| phase 编号、预设、Evidence、Iron Law 概念 | [references/glossary.md](references/glossary.md) |
| 完整配置 schema | [.dev-flow.config.example.md](.dev-flow.config.example.md) |
| 多环境配置覆盖 | [references/environments.md](references/environments.md) |
| CI/CD 门禁复跑 | [references/cicd.md](references/cicd.md) |
| 安全扫描桥接 | [references/security.md](references/security.md) |
| 可观测性规范 | [references/observability.md](references/observability.md) |
| 学习沉淀、度量、PR 流程 | [references/learning-pipeline.md](references/learning-pipeline.md) |
| 执行保障层（编辑期拦截/checker/verify-change/push 门禁） | [references/gates.md](references/gates.md) |
| 部署发布面（预检/门禁/回滚声明/健康检查） | [references/deploy.md](references/deploy.md) |
| 架构体检与重构立项（arch-scan） | `phases/15-arch-scan.md`（`/dev-flow:arch-scan`） |
| 文档/提示词写作标准（pointer/负载/禁否定式/失败类型选形式/微测） | [references/writing-for-agents.md](references/writing-for-agents.md) |
| 系统集成方法论 | [references/integration.md](references/integration.md) |
| 共享 phase 步骤 | [phases/_common.md](phases/_common.md) |

## 安装矩阵

### Claude Code 手动安装

Bash / macOS / Linux / Git Bash:

```bash
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git .claude/skills/dev-flow
```

PowerShell:

```powershell
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git .claude\skills\dev-flow
```

### 一键安装脚本

Bash / macOS / Linux / Git Bash:

```bash
bash <(curl -s https://gitee.com/oneHealer/claude-code-dev-flow/raw/main/scripts/install.sh)
```

PowerShell:

```powershell
irm https://gitee.com/oneHealer/claude-code-dev-flow/raw/main/scripts/install.ps1 | iex
```

### Gemini CLI

Bash / macOS / Linux / Git Bash:

```bash
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git .claude/skills/dev-flow
```

PowerShell:

```powershell
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git .claude\skills\dev-flow
```

### Cursor / Copilot CLI / OpenCode

Bash / macOS / Linux / Git Bash:

```bash
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git .claude/skills/dev-flow
```

PowerShell:

```powershell
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git .claude\skills\dev-flow
```

clone 后对应入口文件自动激活：Cursor 读取 `.cursor-plugin/plugin.json`，Copilot 读取 `.github/copilot-instructions.md`，OpenCode 读取 `.opencode/INSTALL.md`。

## 项目结构

```text
claude-code-dev-flow/
├── skills/                  # using-dev-flow 主入口 + 13 个 phase skill
├── phases/                  # phase 执行文件与共享步骤
├── prompts/                 # design / review / test / plan 模板
├── verifiers/               # build / quality / schema / security / coverage 门控
├── patterns/                # backend / db / frontend / orm / workflow pattern
├── helpers/                 # module-nav / db-query / e2e-playwright-patterns
├── references/              # auto-mode / CI / security / glossary / learning
├── state/                   # flow-state / learnings / metrics 模板
└── scripts/                 # install / doctor / bump-version / state engine
```

项目侧通常只需要：

```text
你的项目/
├── .dev-flow/config.md
├── .dev-flow/learnings.md
├── .dev-flow/metrics.md
└── PLAN/
```

## 升级

推荐入口：

```text
/dev-flow:update
```

手动升级，Bash / macOS / Linux / Git Bash:

```bash
cd .claude/skills/dev-flow
git status --short
git rev-parse HEAD
git pull origin main
cd ../../..
bash .claude/skills/dev-flow/scripts/doctor.sh
```

手动升级，PowerShell:

```powershell
Set-Location .claude\skills\dev-flow
git status --short
git rev-parse HEAD
git pull origin main
Set-Location ..\..\..
& .\.claude\skills\dev-flow\scripts\doctor.ps1
```

回滚到升级前 SHA：

Bash / macOS / Linux / Git Bash:

```bash
cd .claude/skills/dev-flow
git checkout <previous-sha>
```

PowerShell:

```powershell
Set-Location .claude\skills\dev-flow
git checkout <previous-sha>
```

项目根的 `.dev-flow/config.md`、`.dev-flow/learnings.md`、`.dev-flow/metrics.md` 和 `PLAN/` 不会被覆盖。

## 贡献

1. Fork [gitee.com/oneHealer/claude-code-dev-flow](https://gitee.com/oneHealer/claude-code-dev-flow)
2. 创建分支：`feature/xxx` 或 `learning/xxx`
3. 提 PR 到 `main`

学习数据、模板优化、pattern 补充都欢迎基于真实使用经验提交。

## 版本历史

- **v3.2.0**（2026-09-01）上游方法论融合：superpowers v6.3 + mattpocock skills（frontier 提问/rulings 账本/debug 回路体系/merge 冲突五步法/三级分流/arch-scan/写作标准/compact 重注入）
- **v3.1.0**（2026-09-01）测试金字塔补强（单测/集成/覆盖率可执行门）+ phase 14 部署发布编排
- **v3.0.0**（2026-09-01）完整工程开发整套 skill：gates 执行保障层 + requirements 需求池 + 配置通用化（⚠️ BREAKING：paths 字段更名，见 [迁移指南](docs/migration-guide-v2-to-v3.md)）
- **v2.3.0**（2026-07-01）phase 重编号 + 10 角色专家组 + debug skill
  - PR1: phase 08-13 重编号，merge-verify 提前到 08（⚠️ BREAKING）
  - PR2: 10 角色动态专家组 + patterns/ai/（AI 角色由 config.ai.enabled 控制）
  - PR3: /dev-flow:debug 独立调试 skill（SRE排查树 / Five Whys / git bisect + 5 语言工具链）
- **v2.2.1**（2026-06-30）企业落地可信度加固
  - 新增状态写入、doctor、pre-commit、CI、安全、可观测、数据库与前后端门禁补强
  - 补齐 quickstart、配置模板、通用工程 patterns 和专家审查任务书证据
- **v2.2.0**（2026-06-26）行业扩展适配 + 框架缺陷修复
  - 新增可选行业 pattern 与数据完整性条件门控
  - 补齐 `.claude/rules/` fallback 治理规则，缺失时降级读取而非静默跳过
  - 强化 `.dev-flow.config.example.md` 与 doctor 示例值拦截
- **v2.1.2**（2026-06-11）README 同步更新 + 全量编码修复
  - README 同步版本徽章、目录架构图、fullstack 模块计数
  - 全量编码扫描并修复 UTF-8 乱码文件，删除生成 HTML 残留
- **v2.1.1**（2026-06-11）skill 目录 kebab-case 归一化 + 全量编码修复
  - 13 个子 skill 目录从 Unicode 冒号变更为 kebab-case，全平台兼容
  - 修复 PowerShell 编码操作导致的 UTF-8 乱码
- **v2.1.0**（2026-05-26）治理规则泛化
- **v2.0.2**（2026-05-15）E2E 方法论合并 + 阶段解耦
- **v2.0.1**（2026-05-15）方法论深度整合 + Full Iron Law
- **v2.0.0**（2026-05-14）多平台插件 + 子 skill 拆分
- **v1.2.0**（2026-05-10）通用插件化重构
- **v1.1.0** Phase 自包含化
- **v1.0.0** 初版发布

## 许可

MIT License，详见 [LICENSE](LICENSE)。
