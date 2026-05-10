# Claude Code Dev-Flow

> **通用开发全流程编排器**：从需求到 commit，13 个 phase 编排。
> 通过 `.dev-flow/config.md` 适配任意技术栈（Java/Python/Node/Go/etc.）。

[![Version](https://img.shields.io/badge/version-1.2.0-blue.svg)](.version)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Source](https://img.shields.io/badge/gitee-claude--code--dev--flow-orange.svg)](https://gitee.com/oneHealer/claude-code-dev-flow)

## ✨ 核心价值

- 🎯 **三档预设路由** — quick (S, 1-3 文件) / standard (M, 4-15 文件) / full (L, 16+ 文件)
- 🔧 **配置注入式** — 项目根放一个 `.dev-flow/config.md` 即可适配
- 📦 **自给自足** — 内置 13 个能力（build / quality-gate / schema-preflight / e2e / mybatis / vue2-element / jdk8-compat 等），不依赖外部项目级 skill
- 🛡️ **质量门控** — 5 硬门 + 1 软门，编译/Lint/设计一致性/浏览器/E2E
- 🤖 **自驱模式** — `/loop /dev-flow:standard` 无人值守跑全流程
- 📊 **学习沉淀** — 每次执行积累经验到 `state/learnings.md`

## 🚀 快速开始

### 1. 安装（任选一种）

```bash
# Option A: clone 到项目内
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git \
  .claude/skills/dev-flow

# Option B: git submodule（团队共享）
git submodule add https://gitee.com/oneHealer/claude-code-dev-flow.git \
  .claude/skills/dev-flow

# Option C: 复制安装
cd /path/to/your/project
bash <(curl -s https://gitee.com/oneHealer/claude-code-dev-flow/raw/main/scripts/install.sh)
```

### 2. 配置（项目根目录）

```bash
mkdir -p .dev-flow
cp .claude/skills/dev-flow/.dev-flow.config.example.md .dev-flow/config.md

# 编辑 .dev-flow/config.md，填入项目实际值（构建命令 / 路径 / DB / 权限注解 等）
$EDITOR .dev-flow/config.md
```

### 3. 体检

```bash
bash .claude/skills/dev-flow/scripts/doctor.sh
```

输出示例：
```
✅ .dev-flow/config.md exists
✅ project.name: my-project
✅ stack.language: java
✅ build.backend_full: cd ktg-mes && mvn clean install -DskipTests
✅ paths.plan_dir: PLAN/
⚠️  test_accounts: empty (E2E 多角色场景受限)
✅ All required fields present.
```

### 4. 使用

```
# 在 Claude Code 中输入：
/dev-flow:quick      # S 级：1-3 文件 / 已知模式
/dev-flow:standard   # M 级：4-15 文件 / 1-2 模块
/dev-flow:full       # L 级：16+ 文件 / 跨模块依赖

# 或单独触发某 phase：
/dev-flow:design <需求描述>
/dev-flow:code-review     # 任意时刻可触发
/dev-flow:e2e             # 跑 E2E 测试
/dev-flow:commit          # 原子提交（不 push）

# 查看进度：
/dev-flow                 # 无参数 → 显示活跃流程进度
```

## 📐 架构

```
你的项目/
├── .dev-flow/
│   └── config.md              ← 唯一项目侧需要写的文件
└── .claude/skills/dev-flow/
    ├── SKILL.md               编排器入口（138 行）
    ├── phases/                13 个 phase 文件
    ├── prompts/               设计/测试/计划模板
    ├── verifiers/             build / quality-gate / schema-preflight / e2e
    ├── patterns/              orm / frontend / backend / language / workflow
    ├── helpers/               module-nav / db-query / e2e-playwright-patterns
    ├── references/            auto-mode / learning-pipeline
    ├── state/                 flow-state / learnings / metrics
    └── scripts/               install / doctor
```

## 📋 13 个 Phase

| # | 命令 | 做什么 |
|---|------|--------|
| 01 | design | 交互式需求梳理 → 13 章设计文档 |
| 02 | review | 4 专家并行评审设计文档（架构/后端/前端/DB） |
| 03 | test-doc | 设计文档 → 测试用例 + 幂等数据 SQL |
| 04 | plan | 防幻觉核实 + 任务级实施计划 |
| 05 | worktree | 隔离 git worktree + 环境初始化 |
| 06 | implement | 按计划执行代码修改，模块级编译验证 |
| 07 | code-review | 4 专家并行审 git diff，Critical 自动修复 |
| 08 | e2e | Playwright 测试生成 + 执行 + 报告 |
| 08b | verify | 业务闭环验证（审计/动线/对齐/数据） |
| 09 | merge-verify | worktree 合并回主工作区 + 1 轮 review/E2E |
| 10 | commit | 原子提交拆分（不自动 push） |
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
  # ...

patterns_enabled:
  - orm/mybatis
  - frontend/vue2-element
  - language/jdk8-compat
  - backend/ruoyi-error
  - workflow/fullstack-module
  # ...
```

完整 230 行 schema 见 [.dev-flow.config.example.md](.dev-flow.config.example.md)。

## 🎨 内置能力库

dev-flow 自给自足，内置 13 个能力（无需安装其他项目级 skill）：

### Verifiers（4 - 主动验证流程）
- **build.md** — 构建验证 4 步序列（清理→预扫描→编译→测试编译）
- **quality-gate.md** — 代码质量门禁（NPE/SQL 注入/命名/错误处理 + stack 分支）
- **schema-preflight.md** — DB / Domain / ORM 三件套对齐
- **e2e.md** — E2E 7 阶段编排（环境→分析→生成→执行→诊断→回归→报告）

### Patterns（6 - 按 stack 启用）
- **orm/mybatis** — MyBatis 6 步规范
- **frontend/vue2-element** — Vue 2 + Element UI 陷阱速查
- **language/jdk8-compat** — JDK 8 兼容性禁用 API 表
- **backend/ruoyi-error** — RuoYi ServiceException 5 类型
- **workflow/fullstack-module** — 9 文件全栈 CRUD 标准序列
- **workflow/coding-standards** — KISS/YAGNI/SOLID/DRY + 命名规范

### Helpers（3 - 工具）
- **module-nav** — 模块导航地图（项目可在 `.dev-flow/modules.md` 自定义）
- **db-query** — DB 查询命令模板（按 db.type 分支）
- **e2e-playwright-patterns** — 10 个 Playwright 模式（toast 竞态/Date 序列化/真实点击/会话复用）

## 🤖 可选增强（plugin skill 集成）

如下 plugin skill 可用时，dev-flow 自动委托对应能力（不可用时降级本地实现）：

| Skill | 委托给 | Phase |
|-------|--------|-------|
| `superpowers:verification-before-completion` | Gate 验证 | 各 phase 完成前 |
| `superpowers:writing-plans` | plan 起草 | 04 |
| `superpowers:requesting-code-review` | review 调度 | 02 / 07 / 09 |
| `superpowers:using-git-worktrees` | worktree 创建 | 05 |
| `superpowers:systematic-debugging` | 错误兜底 | 各 phase |
| `codex:rescue` | 阻塞 ≥3 轮兜底 | 各 phase |

未安装这些 plugin 不影响 dev-flow 基本功能。

## 📈 质量门控

每个 Phase 完成时执行：

```
🔴 硬门（任一不过 → BLOCKED）
G1 任务覆盖     全 Task Done + 无越界 + 需求全实现
G2 编译+Lint    {{config.build.backend_full}} 0 error + lint 0 error
G3 设计一致性    字段/API/权限三点 = design-doc
G4 浏览器验证    core path 走通 + console 0 新增 error
G5 E2E 覆盖     P0 100% + P1 100%

🟡 软门（不过可放行但记录风险）
G6 业务闭环     审计路径 + 用户动线 + 前后端对齐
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
git pull origin main
# 本地 .dev-flow/config.md 和 state/learnings.md 不会被覆盖
```

## 🤝 贡献

dev-flow 欢迎 PR！

1. Fork [gitee.com/oneHealer/claude-code-dev-flow](https://gitee.com/oneHealer/claude-code-dev-flow)
2. 创建分支：`feature/xxx` 或 `learning/xxx`
3. 提 PR 到 `main`

学习数据 / 模板优化 PR 也欢迎（基于真实使用经验）。

## 📜 版本历史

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
