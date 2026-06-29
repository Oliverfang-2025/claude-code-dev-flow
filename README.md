# Claude Code Dev-Flow

> **通用开发全流程编排器**：从需求到 commit，13 个 phase 编排。
> 通过 `.dev-flow/config.md` 适配任意技术栈（Java/Python/Node/Go/etc.）。

[![Version](https://img.shields.io/badge/version-2.2.0-blue.svg)](package.json)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Source](https://img.shields.io/badge/gitee-claude--code--dev--flow-orange.svg)](https://gitee.com/oneHealer/claude-code-dev-flow)

## ✨ 核心价值

- 🎯 **三档预设路由** — quick (S, 1-3 文件) / standard (M, 4-15 文件) / full (L, 16+ 文件)
- 🔧 **配置注入式** — 项目根放一个 `.dev-flow/config.md` 即可适配任意技术栈
- 📦 **方法论内嵌** — 精炼整合 superpowers 全部方法论（TDD / 并行专家调度 / 验证铁律 / 系统化调试 / 需求探索 / 计划编写），无需安装额外插件
- 🛡️ **质量门控** — 5 硬门 + 1 软门 + G7 数据完整性条件硬门（封测启用时），编译/Lint/设计一致性/浏览器/E2E
- 🤖 **Full Iron Law** — `/dev-flow:full` 设计确认后无人值守执行，不得跳过任何阶段
- 📊 **学习沉淀** — 每次执行积累经验到 `.dev-flow/learnings.md`

## 🚀 快速开始

### 1. 安装（按平台选择）

#### Claude Code（插件市场安装 — 推荐）

在 Claude Code 中执行：

```
/plugin add-marketplace git https://gitee.com/oneHealer/claude-code-dev-flow.git
/plugin install dev-flow@onehealer-dev-flow
```

安装后重启会话，输入 `/dev-flow` 即可验证。

#### Claude Code（手动安装）

```bash
# Option A: clone 到项目内
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git \
  .claude/skills/dev-flow

# Option B: git submodule（团队共享）
git submodule add https://gitee.com/oneHealer/claude-code-dev-flow.git \
  .claude/skills/dev-flow

# Option C: 一键安装脚本
cd /path/to/your/project
bash <(curl -s https://gitee.com/oneHealer/claude-code-dev-flow/raw/main/scripts/install.sh)
```

Windows PowerShell：

```powershell
irm https://gitee.com/oneHealer/claude-code-dev-flow/raw/main/scripts/install.ps1 | iex
```

#### Codex CLI / App

```bash
codex plugin marketplace add https://gitee.com/oneHealer/claude-code-dev-flow.git --ref main
codex plugin add dev-flow@onehealer-dev-flow
```

启用专家组并行审查（可选但推荐）：

```toml
# ~/.codex/config.toml
[features]
multi_agent = true
```

未启用 `multi_agent` 时，专家组并行审查会降级为串行执行，功能不丢失。

#### Gemini CLI

```bash
# clone 到项目根目录，GEMINI.md 自动加载
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git .claude/skills/dev-flow
```

#### Cursor / Copilot CLI / OpenCode

```bash
# clone 后对应入口文件自动激活：
# Cursor → .cursor-plugin/plugin.json
# Copilot → .github/copilot-instructions.md
# OpenCode → .opencode/INSTALL.md
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git .claude/skills/dev-flow
```

### 2. 配置（项目根目录）

```bash
mkdir -p .dev-flow
cp .claude/skills/dev-flow/.dev-flow.config.example.md .dev-flow/config.md

# 编辑 .dev-flow/config.md，填入项目实际值（构建命令 / 路径 / DB / 权限注解 等）
$EDITOR .dev-flow/config.md
```

```powershell
# PowerShell
New-Item -ItemType Directory -Force -Path .dev-flow | Out-Null
Copy-Item .claude/skills/dev-flow/.dev-flow.config.example.md .dev-flow/config.md

# 编辑 .dev-flow/config.md，填入项目实际值
notepad .dev-flow/config.md
```

### 3. 体检

```bash
bash .claude/skills/dev-flow/scripts/doctor.sh
```

Windows PowerShell 且没有 Git Bash 时：

```powershell
& .\.claude\skills\dev-flow\scripts\doctor.ps1
```

输出示例：
```
OK   .dev-flow/config.md exists
OK   project.name configured
OK   stack.language configured
OK   build.backend_full configured
OK   paths.plan_dir configured
WARN config still contains generic example values; edit .dev-flow/config.md for your project
Doctor passed with warnings.
```

### 4. 使用

```
# 在 Claude Code / Codex 中输入：
/dev-flow:quick      # S 级：轻量流程，跳过设计评审(review)、测试文档(test-doc)、E2E、merge-verify
/dev-flow:standard   # M 级：完整主流程，按改动范围减少专家视角
/dev-flow:full       # L 级：完整主流程，专家全量审查

# 或单独触发某 phase：
/dev-flow:design <需求描述>
/dev-flow:code-review     # 任意时刻可触发
/dev-flow:e2e             # 跑 E2E 测试
/dev-flow:commit          # 原子提交（不 push）

# 查看进度：
/dev-flow                 # 无参数 → 显示活跃流程进度
```

新手首次使用建议从 `/dev-flow:standard` 或 `/dev-flow:full` 开始。`quick` 仍会创建 design、plan、worktree 和 flow-state，不是直接跳到写代码。

#### Full 模式执行规则

`/dev-flow:full` 遵循 **Iron Law 强制性规则**：

1. **Phase 01 (design) 是唯一交互阶段** — 所有需求问题在 design 阶段逐一与您确认
2. **design 文档确认后进入无人值守** — Phase 02~10 自动按序执行，不暂停等待确认
3. **不得跳过任何阶段** — 跳过 = 违反规则，等同于未验证就声称完成

仅在以下情况暂停：阶段执行失败（BLOCKED）、需要外部信息（密码/API Key）、需要手动解决 git 冲突。
## 📐 架构

```
claude-code-dev-flow/
├── .claude-plugin/
│   ├── plugin.json            ← Claude Code 插件注册
│   └── marketplace.json       ← 插件市场注册（自托管 marketplace）
├── .agents/plugins/marketplace.json ← Codex marketplace 注册
├── .codex-plugin/plugin.json  ← Codex 插件注册
├── .cursor-plugin/plugin.json ← Cursor 插件注册
├── gemini-extension.json      ← Gemini CLI 扩展注册
├── CLAUDE.md                  ← Claude Code 入口（→ skills/using-dev-flow/）
├── GEMINI.md                  ← Gemini CLI 入口
├── AGENTS.md                  ← Codex 入口
├── .github/copilot-instructions.md ← Copilot CLI 入口
├── skills/
│   ├── using-dev-flow/        ← 引导 skill（平台检测 + 路由表 + 工具映射）
│   │   └── references/        ← codex-tools / gemini-tools / copilot-tools
│   ├── dev-flow/              ← 主路由 skill（三档预设 + 阶段编排）
│   ├── dev-flow-{phase}/      ← 13 个子 skill（design / plan / implement / ...）
│   ├── dev-flow-user-walkthrough/      ← 用户视角走查 + UX 证据
│   └── dev-flow-plugin-contribution/   ← dev-flow 上游贡献流程
├── phases/                    ← 13 个 phase 执行文件 + _common.md
├── prompts/                   ← 设计/测试/计划模板
├── verifiers/                 ← build / quality-gate / schema-preflight
├── patterns/                  ← orm / frontend / backend / language / workflow
├── helpers/                   ← module-nav / db-query / e2e-playwright-patterns
├── references/                ← auto-mode / learning-pipeline
├── state/                     ← flow-state / learnings / metrics 模板
└── scripts/                   ← install / doctor / bump-version
```

**项目侧**只需一个配置文件：

```
你的项目/
├── .dev-flow/
│   └── config.md              ← 唯一项目侧需要写的文件
│   └── learnings.md           ← 学习沉淀（自动生成）
│   └── metrics.md             ← 执行度量（自动生成）
```

## 📋 13 个 Phase

| # | 命令 | 做什么 |
|---|------|--------|
| 01 | design | 交互式需求梳理 → 13 章设计文档 |
| 02 | review | 4 专家并行评审设计文档（架构/后端/前端/DB） |
| 03 | test-doc | 设计文档 → 测试用例 + 幂等数据 SQL + P0/P1/P2 分级 + 四要素验收 |
| 04 | plan | 防幻觉核实 + 任务级实施计划 |
| 05 | worktree | 隔离 git worktree + 环境初始化 |
| 06 | implement | 按计划执行代码修改，模块级编译验证（含 Step 0 环境自检） |
| 07 | code-review | 5 专家并行审 git diff（4 技术域 + 质量审计），Critical 自动修复 |
| 08 | e2e | E2E 测试：5 Phase 条件编排 + 16 门禁 + API/UI 双模式 |
| 08b | verify | 业务闭环验证（复用 e2e 产物，审计/动线/对齐/数据） |
| 09 | merge-verify | worktree 合并回主工作区 + 1 轮 review/E2E |
| 10 | commit | 原子提交拆分 + checkpoint tag 管理（不自动 push） |
| 11 | update | 检查 + 拉取 dev-flow 上游更新 |
| 12 | submit-learnings | 学习数据提交 PR（可选） |

## ⚙️ 配置文件

`.dev-flow/config.md` 通过 YAML frontmatter 描述项目：

```yaml
project:
  name: my-project
  default_branch: main

stack:
  language: java               # java | python | typescript | javascript | go | rust
  jvm_version: 8               # 仅 java
  backend_framework: ruoyi     # ruoyi | spring-boot | express | django | fastapi
  frontend: vue2-element       # vue2-element | vue3 | react | none
  database: postgresql         # postgresql | mysql | sqlite | mongodb | none
  orm: mybatis                 # mybatis | jpa | prisma | sqlalchemy | none

build:
  backend_full: "mvn clean install -DskipTests"
  frontend_install: "npm install"
  health_check: "curl -s http://localhost:8900/actuator/health"
  # ... 详见 .dev-flow.config.example.md

paths:
  plan_dir: "PLAN/"
  java_src: "src/main/java/com/example/{module}/"

# 行业适配可选维度（封测/制造启用 patterns_enabled 含 semicon/* 时生效；通用项目不填，行为不变）
# storage:        # 多存储（timeseries/columnar/object）
# sites: []       # 多基地隔离
# complexity_factors:  # 复杂度多维路由（替代纯文件数）
#   has_state_machine: false
#   involves_lot_traceability: false
  # ...

patterns_enabled:
  - orm/mybatis
  - frontend/vue2-element
  - language/jdk8-compat
  - backend/ruoyi-error
  - workflow/fullstack-module
  # ...

e2e:
  api_prefix: "http://localhost:8900"
  frontend_url: "http://localhost:80"
  test_accounts_ref: "test_accounts"

test_accounts:
  - { username: tester, role: user, purpose: "核心流程验证" }
```

完整 schema 见 [.dev-flow.config.example.md](.dev-flow.config.example.md)。

安装后请把模板中的 `my-project`、`example-project`、`your-project` 等通用示例值改成真实项目值；doctor 会对这些通用示例值给出 warning。

## 🎨 内置能力库

dev-flow 自给自足，内置 12 个能力（无需安装其他项目级 skill）：

### Verifiers（3 - 主动验证流程）
- **build.md** — 构建验证 4 步序列（清理→预扫描→编译→测试编译）
- **quality-gate.md** — 代码质量门禁（NPE/SQL 注入/命名/错误处理 + stack 分支）
- **schema-preflight.md** — DB / Domain / ORM 三件套对齐

### Patterns（6 通用 + 15 封测可选 = 21，按 stack / patterns_enabled 启用）

**通用 Patterns（6，按 stack 启用）**：
- **orm/mybatis** — MyBatis 6 步规范
- **frontend/vue2-element** — Vue 2 + Element UI 陷阱速查
- **language/jdk8-compat** — JDK 8 兼容性禁用 API 表
- **backend/ruoyi-error** — RuoYi ServiceException 5 类型 + DB 约束错误提示映射
- **workflow/fullstack-module** — 11 文件全栈 CRUD 标准序列
- **workflow/coding-standards** — KISS/YAGNI/SOLID/DRY + 命名规范

**半导体封测 Patterns（15，`patterns_enabled` 含 `semicon/*` 时启用，可选）**：
- 后端（10）：secs-gem / stdf-parser / lot-state-machine / recipe-versioning / spc-control-chart / traceability-model / async-messaging / transaction / data-integrity / online-migration
- 前端（5）：workstation-terminal / dashboard / bigdata-table / lot-trace-tree / spc-chart
- 详见 `references/industry-osat.md` 使用边界

### Helpers（3 - 工具）
- **module-nav** — 模块导航地图（项目可在 `.dev-flow/modules.md` 自定义）
- **db-query** — DB 查询命令模板（按 db.type 分支）
- **e2e-playwright-patterns** — 12 个 Playwright 模式（toast 竞态/Date 序列化/真实点击/会话复用/WebSocket 推送断言/性能回归）

## 🧠 内嵌方法论（superpowers 精炼整合）

dev-flow v2.0 已精炼整合 [superpowers](https://github.com/anthropics/superpowers) 全部核心方法论至子 skill 中，无需安装 superpowers 插件：

| 方法论 | 来源 | 内嵌位置 | 覆盖 Phase |
|--------|------|----------|------------|
| 需求探索 + brainstorming | superpowers:brainstorming | dev-flow:design | 01 |
| 并行专家调度 | superpowers:dispatching-parallel-agents | dev-flow:review / dev-flow:code-review | 02 / 07 |
| 计划编写规范 | superpowers:writing-plans | dev-flow:plan | 04 |
| TDD 铁律 + Red-Green-Refactor | superpowers:test-driven-development | dev-flow:implement | 06 |
| Subagent 执行模式 | superpowers:subagent-driven-development | dev-flow:implement | 06 |
| 代码审查反馈处理 | superpowers:receiving-code-review | dev-flow:code-review | 07 |
| 验证铁律 + Gate Function | superpowers:verification-before-completion | phases/_common.md | 全局 |
| 系统化调试 4 阶段 | superpowers:systematic-debugging | phases/_common.md | 全局 |
| Git worktree 管理 | superpowers:using-git-worktrees | dev-flow:worktree | 05 |
| 分支完成流程 | superpowers:finishing-a-development-branch | dev-flow:merge-verify | 09 |

整合原则：精炼不删减（保留核心流程/决策树/anti-pattern），去重下沉（共享逻辑集中在 `_common.md`），中英混合适配。

## 📈 质量门控

每个 Phase 完成时执行：

```
🔴 硬门（任一不过 → BLOCKED）
G1 任务覆盖     全部 Task Done + 无越界 + 需求全实现
G2 编译+Lint    {{config.build.backend_full}} 0 error + lint 0 error
G3 设计一致性    字段/API/权限三点对齐，任一缺失 → BLOCKED
G4 浏览器验证    core path 通 + console 0 error
G5 E2E 覆盖     P0 100% + P1 100%

🟡 软门（不过可放行但记录风险）
G6 业务闭环     审计路径 + 用户动线 + 前后端对齐 + 数据闭环
```

详见 `references/auto-mode.md`。

## 🔌 扩展点

### 自定义模块导航

项目根 `.dev-flow/modules.md` 提供模块清单（dev-flow 启动时优先读取）：

```markdown
| 模块代号 | 业务名 | 后端路径 | 前端路径 | 菜单 ID 范围 |
|---------|------|---------|---------|------------|
| md     | 主数据 | `src/main/java/.../md/` | `views/md/` | 1000-1999 |
```

### 自定义 patterns

项目可在 `.dev-flow/patterns/` 加自定义 pattern，通过 `config.patterns_enabled` 启用：

```yaml
patterns_enabled:
  - orm/mybatis              # 内置
  - custom/your-pattern      # 项目自定义（路径相对项目根）
```

### 自定义构建规则

项目根 `.dev-flow/build-rules.md` 可补充编译错误修复规则（dev-flow `verifiers/build.md` 失败时自动 Read）。

## 📚 进阶

| 主题 | 文件 |
|------|------|
| 无人值守模式 / 质量门控详细规则 | [references/auto-mode.md](references/auto-mode.md) |
| 学习沉淀 / 度量 / PR 流程 | [references/learning-pipeline.md](references/learning-pipeline.md) |
| 半导体封测（OSAT）行业使用边界 | [references/industry-osat.md](references/industry-osat.md) |
| 系统集成方法论（对接外部/遗留系统） | [references/integration.md](references/integration.md) |
| Phase 共享步骤模式 | [phases/_common.md](phases/_common.md) |
| 完整配置 schema | [.dev-flow.config.example.md](.dev-flow.config.example.md) |

## 🆙 升级

```bash
# 在项目目录中
/dev-flow:update
```

或手动：

```bash
cd .claude/skills/dev-flow
git status --short
git rev-parse HEAD   # 记录回滚 SHA
git pull origin main
cd ../../..
bash .claude/skills/dev-flow/scripts/doctor.sh
# 项目根 .dev-flow/config.md、.dev-flow/learnings.md、.dev-flow/flow-state/ 不会被覆盖
```

如更新后需要回滚：

```bash
cd .claude/skills/dev-flow
git checkout <previous-sha>
```

## 🤝 贡献

dev-flow 欢迎 PR！

1. Fork [gitee.com/oneHealer/claude-code-dev-flow](https://gitee.com/oneHealer/claude-code-dev-flow)
2. 创建分支：`feature/xxx` 或 `learning/xxx`
3. 提 PR 到 `main`

学习数据 / 模板优化 PR 也欢迎（基于真实使用经验）。

## 📜 版本历史

- **v2.1.1**（2026-06-11）技能目录 kebab-case 归一化 + 全量编码修复
  - 13 个子 skill 目录从 Unicode 冒号变更为 kebab-case（`dev-flow-{phase}`），全平台兼容
  - 修复 PowerShell 编码操作导致的 12 个文件 UTF-8 乱码
  - 保留 skill 逻辑名（`dev-flow:design`）和 CLI 触发（`/dev-flow:design`）不变
- **v2.1.0**（2026-05-26）治理规则泛化
  - 完成证据三列法、澄清阈值、重构纪律、Feedback 生命周期、产物路径规范、文档状态机
  - pre-commit hook（BOM/CRLF/编码检查 + 临时文件拦截 + 状态检查）
  - 治理规则全盘脱离 MES 项目特定内容，成为通用能力
- **v2.0.2**（2026-05-15）E2E 方法论合并 + 阶段解耦
  - 合并 MES 项目 E2E 实战经验：16 条强制门禁、API 驱动全链路模式、10 个 Playwright 实战模式、测试数据清理
  - 5 个 E2E 模板从骨架升级为完整模板（spec.js 735 行、api-chain 361 行、test-plan 406 行、operations-manual 143 行、business-flow 64 行）
  - e2e Phase 08 重构：8 Phase → 5 Phase + 条件分支（标准模式加载上游产物 / 独立模式分析遗留系统）
  - test-doc Phase 03 新增权威定义：P0/P1/P2 分级模型、四要素 OK 判定、通用测试原则
  - implement Phase 06 新增 Step 0 环境自检 Checklist（7 项）
  - commit Phase 10 新增 checkpoint tag 生命周期管理
  - verify Phase 08b 明确与 e2e 职责分界：复用产物、不重跑 Playwright
  - 4 专家组交叉审核，跨阶段引用双向一致性验证通过
- **v2.0.1**（2026-05-15）方法论深度整合 + Full Iron Law
  - 13 个子 skill SKILL.md 从骨架升级为完整可执行指令文档（~800 → ~2400 行）
  - 精炼整合 superpowers 10 个 skill 全部方法论（TDD/并行调度/验证铁律/系统化调试等）
  - `_common.md` 增强：完整 Gate Function + 4 阶段调试流程 + Rationalization Prevention
  - `/dev-flow:full` Iron Law：design 交互确认 → 无人值守自动执行，不得跳过任何阶段
  - 修复：E2E 路由顺序、冲突处理文档、路径引用修正
- **v2.0.0**（2026-05-14）多平台插件 + 子 skill 拆分 + superpowers 方法论内嵌
  - 6 平台适配：Claude Code / Codex / Cursor / Gemini CLI / Copilot CLI / OpenCode
  - 插件市场注册（`.claude-plugin/marketplace.json`），支持 `/plugin install` 安装
  - 拆分 `skills/dev-flow-*` 13 个子 skill
  - Preset Orchestration 编排逻辑（quick/standard/full 自动链接）
  - 专家组审计修复（10 项 CRITICAL/HIGH/MEDIUM 问题）
- **v1.2.0**（2026-05-10）通用插件化重构
  - 71 处 JS-CIM 硬编码 → 配置占位符
  - 13 个 L1 skill 复刻进 verifiers/patterns/helpers/
  - SKILL.md 384 → 138 行
  - 抽离 references/ 详细规则
  - 删除"自修改 skill 文件"风险
- **v1.1.0** Phase 自包含化（解外部 skill 调用）
- **v1.0.0** 初版发布

## 📄 许可

MIT License — 详见 [LICENSE](LICENSE)。

