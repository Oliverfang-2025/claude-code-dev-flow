# Dev-Flow Multi-Platform Plugin Design

**Date**: 2026-05-14
**Status**: Approved
**Scope**: Restructure claude-dev-flow into a multi-platform plugin following superpowers architecture, with superpowers skill content incrementally merged into dev-flow sub-skills.

## Motivation

dev-flow 当前仅在 Claude Code 中可用，安装方式为脚本复制。目标是参照 superpowers 项目架构，将 dev-flow 重构为：

1. **多平台插件** — 支持 Claude Code、Codex CLI/App、Cursor、Gemini CLI、OpenCode、Copilot CLI 共 6 个平台
2. **多 skill 架构** — 从单个大 skill 拆分为 15+ 独立 skill（主控 + 子 skill）
3. **自包含超集** — 增量合并 superpowers 的 skill 内容，安装后不依赖 superpowers
4. **npm 安装为主** — 一行命令安装，各平台自动识别

## Decisions

| # | 决策 | 选择 | 理由 |
|---|------|------|------|
| D1 | 代码组织 | 单仓库全平台 | 和 superpowers 一致，维护成本低 |
| D2 | 安装方式 | npm 安装为主 | 各平台插件市场最兼容 |
| D3 | skill 结构 | 多 skill 拆分 | 每个 phase 独立 skill，可单独触发 |
| D4 | 拆分粒度 | 按独立功能拆（~10-12 个 skill） | 与 superpowers 对齐，可独立触发 |
| D5 | 主控 skill | 保留路由器 + flow-state | dev-flow 有严格 phase 依赖和跨会话续做需求 |
| D6 | flow-state | 继续用 markdown 文件 | 需要跨会话持久化断点续做 |
| D7 | 共享内容 | 保留顶层 phases/prompts/ 共享库 | 各 skill 通过 Read 引用，不重复 |
| D8 | superpowers 合并 | 增量嵌入对应子 skill | 不产生运行时依赖，自包含 |
| D9 | 版本管理 | 照搬 superpowers bump-version.sh | 统一管理多文件版本号 |
| D10 | 发布渠道 | 保持 gitee 单仓库 | 用户已有仓库和使用习惯 |
| D11 | 版本号 | 从 2.0.0 起跳 | 架构级重大重构 |

## Directory Structure

```
claude-dev-flow/
├── package.json                          ← npm 入口（name: "claude-code-dev-flow"）
├── .version-bump.json                    ← 版本同步配置
├── CLAUDE.md                             ← @引用 skills/using-dev-flow/SKILL.md
├── GEMINI.md                             ← @引用 skills/using-dev-flow/SKILL.md + gemini-tools.md
├── AGENTS.md                             ← @引用 skills/using-dev-flow/SKILL.md + codex-tools.md
├── gemini-extension.json                 ← Gemini CLI 插件注册
├── README.md
├── LICENSE
├── CHANGELOG.md
│
├── .claude-plugin/
│   └── plugin.json                       ← Claude Code 插件注册
├── .codex-plugin/
│   └── plugin.json                       ← Codex 插件注册
├── .cursor-plugin/
│   └── plugin.json                       ← Cursor 插件注册
├── .opencode/
│   ├── INSTALL.md                        ← OpenCode 安装说明
│   └── plugins/
│       └── dev-flow.js                   ← OpenCode 入口
├── .github/
│   └── copilot-instructions.md           ← Copilot CLI 入口
│
├── skills/
│   ├── using-dev-flow/
│   │   ├── SKILL.md                      ← 引导 skill（类似 using-superpowers）
│   │   └── references/
│   │       ├── codex-tools.md
│   │       ├── copilot-tools.md
│   │       └── gemini-tools.md
│   ├── dev-flow/SKILL.md                 ← 主控：路由 + flow-state + 三档预设
│   ├── dev-flow:design/SKILL.md          ← Phase 01
│   ├── dev-flow:review/SKILL.md          ← Phase 02
│   ├── dev-flow:test-doc/SKILL.md        ← Phase 03
│   ├── dev-flow:plan/SKILL.md            ← Phase 04
│   ├── dev-flow:worktree/SKILL.md        ← Phase 05
│   ├── dev-flow:implement/SKILL.md       ← Phase 06
│   ├── dev-flow:code-review/SKILL.md     ← Phase 07
│   ├── dev-flow:e2e/
│   │   ├── SKILL.md                      ← Phase 08
│   │   └── templates/
│   │       ├── api-chain.spec.js.tmpl
│   │       ├── business-flow.md.tmpl
│   │       ├── operations-manual.md.tmpl
│   │       ├── spec.js.tmpl
│   │       └── test-plan.md.tmpl
│   ├── dev-flow:verify/SKILL.md          ← Phase 08b
│   ├── dev-flow:merge-verify/SKILL.md    ← Phase 09
│   ├── dev-flow:commit/SKILL.md          ← Phase 10
│   ├── dev-flow:update/SKILL.md          ← Phase 11
│   └── dev-flow:submit-learnings/SKILL.md← Phase 12
│
├── phases/                               ← 共享执行指令（各 skill 通过 Read 引用）
├── prompts/                              ← 共享模板
├── verifiers/                            ← 共享验证器
├── patterns/                             ← 共享模式
├── helpers/                              ← 共享工具
├── state/                                ← 共享状态模板
├── references/                           ← 共享参考文档
│
├── scripts/
│   ├── bump-version.sh                   ← 版本同步
│   ├── doctor.sh                         ← 环境诊断
│   ├── install.sh                        ← Claude Code 安装（兼容）
│   └── install.ps1                       ← Windows 安装（兼容）
│
├── hooks/
│   └── hooks-cursor.json                 ← Cursor hooks
└── assets/                               ← 图标等资源
```

## Skill Mapping

| skill name | 来源 | description 触发词 |
|---|---|---|
| `using-dev-flow` | 新增（参照 using-superpowers） | 会话启动引导，教 AI 何时调用各 skill |
| `dev-flow` | 现有 SKILL.md 重构 | `/dev-flow`、三档预设、flow-state 管理 |
| `dev-flow:design` | commands/design.md + phases/01-design.md + superpowers:brainstorming | "需求梳理"、"设计"、"从设计开始" |
| `dev-flow:review` | commands/review.md + phases/02-review.md + superpowers:requesting-code-review + dispatching-parallel-agents | "评审设计"、"design review" |
| `dev-flow:test-doc` | commands/test-doc.md + phases/03-test-doc.md | "写测试文档"、"test doc" |
| `dev-flow:plan` | commands/plan.md + phases/04-plan.md + superpowers:writing-plans | "做计划"、"plan"、"实施计划" |
| `dev-flow:worktree` | commands/worktree.md + phases/05-worktree.md + superpowers:using-git-worktrees | "建 worktree"、隔离开发 |
| `dev-flow:implement` | commands/implement.md + phases/06-implement.md + superpowers:executing-plans + subagent-driven-development + test-driven-development | "实现"、"implement" |
| `dev-flow:code-review` | commands/code-review.md + phases/07-code-review.md + superpowers:requesting-code-review + dispatching-parallel-agents + receiving-code-review | "审查代码"、"code review" |
| `dev-flow:e2e` | e2e-test SKILL.md 通用化 + phases/08-e2e.md + verifiers/e2e.md | "跑 E2E"、"测试" |
| `dev-flow:verify` | phases/08b-verify.md + superpowers:verification-before-completion | "验证"、"业务验证" |
| `dev-flow:merge-verify` | phases/09-merge-verify.md + superpowers:finishing-a-development-branch | "合并验证"、"merge" |
| `dev-flow:commit` | phases/10-commit.md + commands/commit.md | "提交"、"commit" |
| `dev-flow:update` | phases/11-update.md + commands/update.md | "更新 dev-flow" |
| `dev-flow:submit-learnings` | phases/12-submit-learnings.md + superpowers:writing-skills（精简） | "提交学习数据" |

## Skill Internal Structure

### Sub-skill Unified Template

每个子 skill 的 SKILL.md 遵循统一结构：

```yaml
---
name: dev-flow:{phase}
description: "{触发词列表}"
---
```

```markdown
# {Phase 名称}

{一句话概述}

## 前置检查
- 验证 flow-state 中前置阶段 = completed（code-review 除外）
- 前置不满足 → 提示先做缺失阶段 / 用户确认跳过

## 项目配置
Read .dev-flow/config.md，缓存 config

## 执行步骤
Read phases/{NN}-{phase}.md，按指令执行
占位符按 config 替换

## 使用模板
{本 phase 引用的 prompts/ 文件}

## 平台适配
{专有工具降级规则}

## 完成动作
Read phases/_common.md §update-flow-state
Read phases/_common.md §capture-learning
输出完成信息 + 建议下一步
```

### using-dev-flow（引导 skill）

参照 superpowers:using-superpowers（~120 行），核心内容：
1. 平台检测 — 加载对应 references/{platform}-tools.md
2. 触发规则 — 1% 原则：有任何可能涉及开发任务就检查 skill
3. skill 优先级表 — 按场景列出该调用哪个 skill
4. 三档预设路由说明 — quick/standard/full 判断标准
5. 平台工具映射 — Agent() → spawn_agent() 等替换规则

### dev-flow（主控 skill）

从现有 SKILL.md 重构，**只保留路由和 flow-state 管理**：

```
用户输入 → 解析参数 → 加载 config → 查找/创建 flow-state
  │
  ├─ 无参 → 扫描 flow-state → 进度概览 / 操作清单
  ├─ quick → 调用 implement → code-review → commit
  ├─ standard → design → plan → worktree → implement → code-review → e2e → verify → merge-verify → commit
  ├─ full → design → review → test-doc → plan → ... → commit
  └─ 单个 phase → 调用对应子 skill
```

### dev-flow:design（设计 skill 示例）

```markdown
# Design: 需求梳理与设计文档

> 合并自 superpowers:brainstorming v5.1.0 + dev-flow phase 01

## Part I: Brainstorming（来自 superpowers）
{brainstorming SKILL.md 全文}

## Part II: Design Document（dev-flow 增量）
{phases/01-design.md 内容}
- 加载 .dev-flow/config.md 注入技术栈
- 使用 prompts/design-template.md 产出 13 章设计文档
- 创建 flow-state 文件
```

## Superpowers Merge Mapping

### Skills merged into sub-skills

| superpowers skill | dev-flow 子 skill | 合并方式 |
|---|---|---|
| `brainstorming` (164 行) | `dev-flow:design` | 全文作为前半段，dev-flow 13 章模板作为后半段增量 |
| `writing-plans` (152 行) | `dev-flow:plan` | 全文嵌入，dev-flow 防幻觉核实 + config 占位符替换增量 |
| `using-git-worktrees` (215 行) | `dev-flow:worktree` | 全文嵌入，dev-flow 环境初始化 + config 路径增量 |
| `executing-plans` (70 行) + `subagent-driven-development` (279 行) + `test-driven-development` (371 行) | `dev-flow:implement` | 三个 skill 合并嵌入，dev-flow 模块级编译验证 + verifier 增量 |
| `requesting-code-review` (103 行) + `dispatching-parallel-agents` (182 行) | `dev-flow:code-review` + `dev-flow:review` | 并行调度逻辑嵌入两者 |
| `receiving-code-review` (213 行) | `dev-flow:code-review` | 嵌入 code-review skill |
| `finishing-a-development-branch` (251 行) | `dev-flow:merge-verify` | 全文嵌入，dev-flow 2 轮 review + 2 轮 E2E 增量 |
| `writing-skills` (655 行，精简) | `dev-flow:submit-learnings` | skill 优化部分嵌入学习提交 |

### Capabilities embedded into shared layer

| superpowers 能力 | 嵌入位置 | 理由 |
|---|---|---|
| `verification-before-completion` (139 行) | `phases/_common.md §gate-verification` | 每个 phase 都需要 |
| `systematic-debugging` (296 行) | `phases/_common.md §error-handling` | 错误兜底 |
| `test-driven-development` (371 行) | 同时嵌入 `phases/06-implement.md §TDD` | implement 的子流程 |

### Runtime dependency

```
dev-flow 安装后：
  ✅ 自包含 — 不需要 superpowers 已安装
  ✅ 可与 superpowers 共存 — skill name 不同（dev-flow:design vs brainstorming），不冲突
  ✅ 版本追踪 — 每个子 skill 标注合并的 superpowers 版本（当前 v5.1.0）
```

## E2E Skill Incremental Merge

### Source comparison

| 来源 | 行数 | 特点 |
|---|---|---|
| `.claude/skills/e2e-test/SKILL.md` | 1434 | 完整版，含 8 阶段、智能模块识别、链式依赖、会话复盘防回归 |
| `e2e-test/SKILL.md` | 1433 | 同上（仅 frontmatter 和密码不同） |
| `verifiers/e2e.md` | ~120 | 精简版复刻 |
| `helpers/e2e-playwright-patterns.md` | ~80 | Playwright 模式速查 |
| `phases/08-e2e.md` | ~100 | Phase 08 执行指令 |

### Merge strategy

1. **以 e2e-test SKILL.md 为主体**（1434 行），通用化处理：
   - 去掉 MES 硬编码 → `{{config.test.*}}` 占位符
   - 模块映射表 → 从 `config.e2e.module_map` 读取
   - 密码/URL → 参数化
2. **去重删除** `verifiers/e2e.md` 和 `helpers/e2e-playwright-patterns.md`（内容已包含在主体中）
3. **phases/08-e2e.md 的 Gate + flow-state 逻辑** → 合并到 `dev-flow:e2e` SKILL.md 末尾
4. **模板文件** → 移入 `skills/dev-flow:e2e/templates/`
5. **MES 专用 playbook**（wm-material-zone-e2e-playbook.md 等）→ 不合入，留给项目级 config 扩展

### Generalization example

```markdown
# Before (MES hardcoded)
env: { ...process.env, PGPASSWORD: 'yxkj123' }

# After (parameterized)
env: { ...process.env, PGPASSWORD: '{{config.test.db_password}}' }
```

## Multi-Platform Plugin Registration

### .claude-plugin/plugin.json

```json
{
  "name": "dev-flow",
  "version": "2.0.0",
  "description": "13-phase orchestrated dev workflow from design to commit. Self-contained with superpowers methodology built in.",
  "author": { "name": "oneHealer", "url": "https://gitee.com/oneHealer/claude-code-dev-flow" },
  "homepage": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "repository": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "license": "MIT",
  "keywords": ["dev-flow", "workflow", "design", "code-review", "e2e", "commit", "brainstorming", "planning", "tdd", "debugging"],
  "skills": "./skills/",
  "interface": {
    "displayName": "Dev-Flow",
    "shortDescription": "Orchestrated dev workflow from design to commit",
    "longDescription": "Self-contained development pipeline merging superpowers methodology with 13-phase orchestration. Includes brainstorming, TDD, systematic debugging, code review, E2E testing, and atomic commits.",
    "category": "Coding",
    "capabilities": ["Interactive", "Read", "Write"],
    "defaultPrompt": ["I want to build a new feature", "帮我开发一个新功能", "修个 bug", "从设计开始", "完整流程"],
    "websiteURL": "https://gitee.com/oneHealer/claude-code-dev-flow",
    "brandColor": "#4CAF50",
    "logo": "./assets/dev-flow-icon.png"
  }
}
```

### .codex-plugin/plugin.json

同 .claude-plugin 结构，skills 指向 `./skills/`，interface 相同。

### .cursor-plugin/plugin.json

```json
{
  "name": "dev-flow",
  "displayName": "Dev-Flow",
  "description": "13-phase orchestrated dev workflow from design to commit",
  "version": "2.0.0",
  "author": { "name": "oneHealer", "url": "https://gitee.com/oneHealer/claude-code-dev-flow" },
  "homepage": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "repository": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "license": "MIT",
  "keywords": ["dev-flow", "workflow", "design", "code-review", "e2e"],
  "skills": "./skills/",
  "agents": "./agents/",
  "hooks": "./hooks/hooks-cursor.json"
}
```

### gemini-extension.json

```json
{
  "name": "dev-flow",
  "description": "13-phase orchestrated dev workflow with built-in superpowers methodology",
  "version": "2.0.0",
  "contextFileName": "GEMINI.md"
}
```

### .opencode/INSTALL.md

安装命令：`{ "plugin": ["dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git"] }`

### .github/copilot-instructions.md

`@./skills/using-dev-flow/SKILL.md` + `@./skills/using-dev-flow/references/copilot-tools.md`

### Platform entry files

| 文件 | 内容 |
|---|---|
| `CLAUDE.md` | `@./skills/using-dev-flow/SKILL.md` |
| `GEMINI.md` | `@./skills/using-dev-flow/SKILL.md` + `@./skills/using-dev-flow/references/gemini-tools.md` |
| `AGENTS.md` | `@./skills/using-dev-flow/SKILL.md` + `@./skills/using-dev-flow/references/codex-tools.md` |

### Installation commands

```bash
# Claude Code
claude plugin add dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git

# Codex CLI
codex plugin add dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git

# Gemini CLI
gemini plugin add dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git

# OpenCode — opencode.json 中添加 plugin 行

# npm 通用
npm install dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git

# 兼容旧方式
bash scripts/install.sh / powershell scripts/install.ps1
```

### .version-bump.json

```json
{
  "currentVersion": "2.0.0",
  "files": [
    { "path": "package.json", "field": "version" },
    { "path": ".claude-plugin/plugin.json", "field": "version" },
    { "path": ".codex-plugin/plugin.json", "field": "version" },
    { "path": ".cursor-plugin/plugin.json", "field": "version" },
    { "path": "gemini-extension.json", "field": "version" },
    { "path": "skills/dev-flow/SKILL.md", "field": "version", "linePattern": "^version:" },
    { "path": "skills/using-dev-flow/SKILL.md", "field": "version" }
  ],
  "audit": {
    "exclude": [".git/", "node_modules/", "docs/", "assets/"]
  }
}
```

## Shared File Changes

### Modified files (~9)

| 文件 | 改动 |
|---|---|
| `phases/_common.md` | 新增平台适配段（Skill/AskUserQuestion 条件分支）+ 嵌入 verification-before-completion + systematic-debugging |
| `phases/05-worktree.md` | 新增 Step 0 环境检测（内联 git 命令） |
| `phases/06-implement.md` | 图谱工具降级标注 + TDD 段嵌入 |
| `phases/07-code-review.md` | Skill() → 条件分支 |
| `phases/08-e2e.md` | Skill() → 条件分支 |
| `phases/08b-verify.md` | AskUserQuestion → 条件分支 |
| `phases/09-merge-verify.md` | Skill() → 条件分支 |
| `phases/10-commit.md` | AskUserQuestion → 条件分支 |
| `phases/12-submit-learnings.md` | AskUserQuestion → 条件分支 |

### Unchanged shared files

- `phases/01-design.md`、`phases/03-test-doc.md`、`phases/11-update.md`
- 全部 `prompts/*.md`
- 全部 `patterns/**/*.md`
- `helpers/module-nav.md`、`helpers/db-query.md`
- `state/*.md`
- `references/auto-mode.md`、`references/learning-pipeline.md`

## Files to Delete

| 路径 | 原因 |
|---|---|
| `commands/` | 逻辑已合并到各子 skill |
| `codex/` | 已拆分融入 skills/ + .codex-plugin/ |
| `SKILL.md`（根目录） | 重构为 skills/dev-flow/SKILL.md |
| `.claude/settings.json` | npm 安装模式不需要 |
| `.claude/settings.local.json` | 同上 |
| `verifiers/e2e.md` | 已合入 skills/dev-flow:e2e/ |
| `helpers/e2e-playwright-patterns.md` | 已合入 skills/dev-flow:e2e/ |

## Migration Order

```
Phase 1: 骨架搭建
  → 目录结构 + 所有 plugin.json + package.json + CLAUDE.md/GEMINI.md/AGENTS.md

Phase 2: 引导 skill
  → using-dev-flow/SKILL.md + references/*.md

Phase 3: 主控 skill
  → 重构 SKILL.md → skills/dev-flow/SKILL.md

Phase 4: 子 skill（按依赖顺序）
  → dev-flow:design → dev-flow:plan → dev-flow:worktree → dev-flow:implement
  → dev-flow:review → dev-flow:code-review
  → dev-flow:test-doc → dev-flow:e2e → dev-flow:verify → dev-flow:merge-verify
  → dev-flow:commit → dev-flow:update → dev-flow:submit-learnings

Phase 5: 共享层适配
  → 修改 phases/_common.md 等共享文件的平台适配
  → 删除废弃文件/目录

Phase 6: 工具链
  → bump-version.sh + .version-bump.json
  → 更新 README.md、CHANGELOG.md

Phase 7: 验证
  → 本地 npm install 测试
  → Claude Code 端到端 /dev-flow:quick 测试
```

## Sub-skill Platform Adaptation Summary

| skill | 需平台适配的专有工具 |
|---|---|
| `dev-flow:design` | `Skill("brainstorming")` → 直接嵌入，无需调用 |
| `dev-flow:review` | `AskUserQuestion`、`Agent()` 并行 |
| `dev-flow:plan` | `Skill("writing-plans")` → 直接嵌入 |
| `dev-flow:worktree` | `EnterWorktree` → `git worktree add` |
| `dev-flow:implement` | `Skill("executing-plans")` → 嵌入、图谱工具降级 |
| `dev-flow:code-review` | `Skill("requesting-code-review")` → 嵌入、`Agent()` 并行 |
| `dev-flow:e2e` | `Skill("e2e-test")` → 嵌入、配置通用化 |
| `dev-flow:verify` | `AskUserQuestion` |
| `dev-flow:merge-verify` | `Skill("finishing-a-development-branch")` → 嵌入、worktree 操作 |
| `dev-flow:commit` | `AskUserQuestion`（用户确认提交） |
| `dev-flow:submit-learnings` | `AskUserQuestion`（push 前确认） |
| `dev-flow:test-doc` | 无专有工具 |
| `dev-flow:update` | 无专有工具 |

## Superpowers Version Sync Strategy

当 superpowers 发布新版本时：
1. `bump-version.sh` 增加 `--sync-superpowers <path>` 选项
2. 对比每个合并点的 diff，标记需要更新的内容
3. 手动 review 后合并（skill 内容需适配 dev-flow 的 config 注入和 flow-state 逻辑）

## .dev-flow/config.md Schema Additions

需新增以下字段以支持 e2e 通用化：

```yaml
e2e:
  module_map:        # 模块名称到路径的映射
    物料管理: /mes/md/material
    工步管理: /mes/pro/step
  test_accounts:     # 测试账号矩阵
    - username: admin
      password: "{{env.TEST_ADMIN_PASSWORD}}"
      role: admin
  db_password: "{{env.PGPASSWORD}}"
  api_prefix: /api
```
