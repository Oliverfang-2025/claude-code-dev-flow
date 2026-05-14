# Codex Plugin Adaptation Design

**Date**: 2026-05-13
**Status**: Approved
**Scope**: Make dev-flow work as a Codex CLI/App plugin with full parity

## Motivation

dev-flow 当前仅在 Claude Code 中可用（依赖 Skill 工具、commands/*.md 斜杠命令、AskUserQuestion、EnterWorktree 等专有机制）。目标是在保持 Claude Code 版本不变的前提下，通过双入口 + 共享内容的方式，让 dev-flow 作为 Codex 插件运行，13 个 phase 全部可用。

## Decisions

| # | 决策 | 选择 | 理由 |
|---|------|------|------|
| D1 | 目标形式 | Codex 插件（.codex-plugin/plugin.json） | dev-flow 有 13 phase，需要 skill 结构化组织 |
| D2 | 触发方式 | 混合（自然语言 + `/dev-flow:*` 显式入口） | 兼顾 Codex 原生和用户已有心智模型 |
| D3 | 适配范围 | 完整对等（全部 13 phase + worktree 沙箱 + subagent 并行） | 用户要求 |
| D4 | 上游 skill 依赖 | 假设 superpowers 可能已安装，未装走本地降级 | superpowers 已有 Codex 插件版本 |
| D5 | 代码组织 | 单仓库双构建（sync 脚本打包发布） | 两平台机制差异大，条件分支不如构建时分离干净 |

## Architecture

```
claude-dev-flow/                      ← 单仓库
├── SKILL.md                          ← Claude Code 入口（不变）
├── commands/                         ← Claude Code 斜杠命令（不变）
├── codex/                            ← 🆕 Codex 专有入口层
│   ├── SKILL.md                      ← 合并 SKILL.md + 16 commands 路由
│   ├── references/
│   │   └── platform-tools.md         ← 工具映射 + 环境检测 + 降级规则
│   └── .codex-plugin/
│       └── plugin.json               ← Codex 插件注册
├── phases/                           ← 共享（两平台共读）
├── verifiers/                        ← 共享
├── patterns/                         ← 共享
├── helpers/                          ← 共享
├── prompts/                          ← 共享
├── references/                       ← 共享（codex/references/ 打包时合并进来）
├── state/                            ← 共享
└── scripts/
    └── sync-to-codex-plugin.sh       ← 🆕 打包发布脚本
```

打包后目录结构（Codex 插件安装后）：

```
skills/dev-flow/                      ← Codex 插件根
├── SKILL.md                          ← 来自 codex/SKILL.md
├── .codex-plugin/
│   └── plugin.json
├── phases/                           ← 共享
├── verifiers/                        ← 共享
├── patterns/                         ← 共享
├── helpers/                          ← 共享
├── prompts/                          ← 共享
├── references/                       ← 共享 + platform-tools.md 合并
├── state/                            ← 共享
└── scripts/
    └── doctor.sh                     ← 共享
```

## New Files

### 1. codex/SKILL.md (~180 lines)

Codex 主控编排器，吸收原有 SKILL.md + 16 个 commands 的路由逻辑。

**结构**：

```
§0  平台检测 — Read references/platform-tools.md，获取工具映射
§0b 全局工具替换规则（见下方）
§1  项目配置加载 — 复用 SKILL.md §项目配置加载（Read .dev-flow/config.md）
§2  触发路由 — 合并 16 个 commands 的路由表
§3  三档预设路由 — 与 Claude Code 版一致
§4  执行流程 — 复用 SKILL.md §执行流程，替换专有工具
§5  无参行为 — 扫描 flow-state → 进度概览
§6  内置能力库 — 与 Claude Code 版一致
§7  上游 skill 依赖 — 同降级模式
§8  版本 + 安装路径
```

**§0b 全局工具替换规则**（C1 修正 — 确保 Codex agent 读取 phase 文件时自动翻译工具名）：

```
读取 phase 文件时，将以下 Claude Code 工具名自动替换为 Codex 等效：
- Agent()        → spawn_agent()
- Skill("name")  → Read 对应文件路径并执行
- AskUserQuestion → 直接输出问题，等待用户下一条消息回复
- EnterWorktree  → git worktree add -b {branch} {path} && cd {path}
- ExitWorktree   → cd 回主目录 + git worktree remove
- TodoWrite      → update_plan
此规则在整个 dev-flow 会话期间持续有效。
```

**触发路由表**（§2）：

| 用户说 | 路由到 |
|--------|--------|
| "新功能" / "从设计开始" / "完整流程" / `/dev-flow:full` | full: 01→02→03→04→05→06→07→08→08b→09→10 |
| "新模块" / "标准开发" / `/dev-flow:standard` | standard: 01→04→05→06→07→08→08b→09→10 |
| "修个 bug" / "加字段" / "小改动" / `/dev-flow:quick` | quick: 06→07→10 |
| "审查代码" / "code review" / `/dev-flow:code-review` | Phase 07 |
| "跑 E2E" / "测试" / `/dev-flow:e2e` | Phase 08 |
| "提交" / "commit" / `/dev-flow:commit` | Phase 10 |
| `/dev-flow:design` | Phase 01 |
| `/dev-flow:review` | Phase 02 |
| `/dev-flow:test-doc` | Phase 03 |
| `/dev-flow:plan` | Phase 04 |
| `/dev-flow:worktree` | Phase 05 |
| `/dev-flow:implement` | Phase 06 |
| `/dev-flow:merge-verify` | Phase 09 |
| `/dev-flow:update` | Phase 11 |
| `/dev-flow:submit-learnings` | Phase 12 |
| `/dev-flow` (无参) | 无参行为：扫描 flow-state |

**description 字段**（决定 Codex 触发时机）：

```
"Use when starting a non-trivial development task. Routes by complexity: quick (1-3 files) / standard (4-15 files) / full (16+ files). Triggers: 'dev-flow', '/dev-flow:*', 'orchestrated dev workflow', '从设计开始', '完整流程', '新功能', '新模块', '修 bug', 'code review', '跑测试', '提交代码', 'start design', 'implement feature', 'bug fix'. Skip for: single-line fixes, doc-only changes, exploration questions."
```

**与 Claude Code SKILL.md 差异**：

| 方面 | Claude Code | Codex |
|------|-------------|-------|
| 入口 | commands/*.md 触发 | 合并到路由表 |
| 参数 | $ARGUMENTS 变量 | 从用户消息提取 |
| Skill 调用 | Skill("name") 工具 | Read 文件路径并执行 |
| 用户交互 | AskUserQuestion | 直接输出问题等待回复 |
| Worktree | EnterWorktree 工具 | git worktree add + 沙箱检测 |
| subagent | Agent() | spawn_agent |

> **C2 注记**：plugin.json `"skills": "./"` 需实测验证 Codex 是否正确从根目录加载 SKILL.md（superpowers 使用 `"skills": "./skills/"` 有子目录）。如果实测不工作，改为在根目录创建 `skills/` 子目录放 SKILL.md。

### 2. codex/references/platform-tools.md (~50 lines)

工具映射表 + 环境检测 + 降级规则。

**工具映射**：

| Claude Code | Codex CLI | 说明 |
|-------------|-----------|------|
| Skill("name") | 直接 Read 文件并执行 | Codex 原生加载 |
| Agent(type, prompt) | spawn_agent(prompt) | 需 multi_agent=true |
| 多个 Agent 并行 | 多个 spawn_agent | 同上 |
| Agent 返回结果 | wait_agent | 等待完成 |
| TodoWrite | update_plan | 任务追踪 |
| AskUserQuestion | 输出问题等待用户回复 | 无专属工具 |
| EnterWorktree | git worktree add + cd | 直接 git 命令 |
| ExitWorktree | cd 回主目录 + git worktree remove | 同上 |
| Read/Write/Edit | 原生文件工具 | 等价 |
| Bash | 原生 shell 工具 | 等价 |
| Glob/Grep | 原生搜索工具 | 等价 |

**环境检测**（复用 superpowers 成熟模式）：

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

| Linked Worktree? | Detached HEAD? | 环境 | 行为 |
|---|---|---|---|
| No | No | 正常（Codex CLI / Claude Code） | 完整 worktree 流程 |
| Yes | Yes | Codex App 沙箱 | 跳过创建，handoff 模式 |
| Yes | No | Codex App 全权限 | 跳过创建，完整 finishing |
| No | Yes | 异常 | 创建 worktree，警告 |

**MCP 图谱工具降级**：get_minimal_context / query_graph 等不可用时跳过，用 Grep 替代。

**Multi-Agent 配置**：用户需在 `~/.codex/config.toml` 添加 `[features] multi_agent = true`。未配置时 4 专家并行降级为串行。

### 3. codex/.codex-plugin/plugin.json (~25 lines)

```json
{
  "name": "dev-flow",
  "version": "1.2.0",
  "description": "Orchestrated development workflow: design → review → test → implement → E2E → commit. Routes by complexity: quick / standard / full.",
  "author": {
    "name": "jasper",
    "url": "https://gitee.com/oneHealer/claude-code-dev-flow"
  },
  "homepage": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "repository": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "license": "MIT",
  "keywords": [
    "dev-flow", "workflow", "design", "code-review",
    "e2e", "commit", "development-pipeline"
  ],
  "skills": "./",
  "interface": {
    "displayName": "Dev-Flow",
    "shortDescription": "Orchestrated dev workflow from design to commit",
    "longDescription": "13-phase development pipeline with quality gates, parallel expert review, E2E testing, and atomic commits. Adapts to any tech stack via .dev-flow/config.md.",
    "category": "Coding",
    "capabilities": ["Interactive", "Read", "Write"],
    "defaultPrompt": [
      "I want to build a new feature",
      "帮我开发一个新功能",
      "修个 bug"
    ]
  }
}
```

### 4. scripts/sync-to-codex-plugin.sh (~120 lines)

打包发布脚本，职责：

1. 预检 codex/SKILL.md、codex/.codex-plugin/plugin.json 存在
2. 创建临时目录
3. 复制共享内容（phases/、verifiers/、patterns/、helpers/、prompts/、references/、state/、scripts/doctor.sh）
4. 打平 Codex 入口（codex/SKILL.md → 根 SKILL.md；codex/references/platform-tools.md → references/ 合并；codex/.codex-plugin/plugin.json → .codex-plugin/）
5. 排除 Claude Code 专有（commands/、CLAUDE.md、codex/ 源目录）
6. 可选推送到 Codex 插件仓库并开 PR

**排除列表**：

```
/.claude/
/.codex/
/.git/
/commands/
/codex/                  ← 源码入口层，已打平到根
/docs/                   ← C7 修正：内部设计文档不打包
/scripts/sync-to-codex-plugin.sh
/REFACTOR_NOTES.md
/CLAUDE.md
```

**包含确认**（C9）：`.dev-flow.config.example.md` 和 `scripts/doctor.sh` 需包含在打包中（doctor.sh 引用前者），rsync 默认会包含——无需特殊处理。

## Shared File Changes

### phases/_common.md (~8 lines)

```diff
 ## §gate-verification
-调用方式：传入本 phase 的 Gate 清单，让该 skill 执行
+调用方式：传入本 phase 的 Gate 清单
+- Claude Code: 调用 Skill("superpowers:verification-before-completion")
+- Codex: 直接按下方 Gate 清单逐项执行验证命令
 如果 superpowers:verification-before-completion 不可用，降级为本地手工 Gate 检查。

 ## §error-handling-pattern
-| 不可恢复 | AskUserQuestion 暂停 |
+| 不可恢复 | 输出问题暂停等待用户回复（Claude Code: AskUserQuestion；Codex: 直接提问） |
```

### phases/05-worktree.md (~12 lines)

新增 Step 0 环境检测（C6 修正 — 内联 3 条 git 命令，不引用外部文件，确保两平台都能执行）。修改 Step 2 的 EnterWorktree 为条件分支。

```diff
+### Step 0: 环境检测
+运行以下三条 git 命令检测当前环境：
+```bash
+GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
+GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
+BRANCH=$(git branch --show-current)
+```
+- GIT_DIR != GIT_COMMON → 已在 linked worktree，跳过创建，直接环境初始化
+- BRANCH 为空 → detached HEAD，无法创建分支（Codex App 沙箱），handoff 模式
+
 ### Step 2: Create Worktree
-使用 `EnterWorktree` 工具创建，切换到新 worktree
+创建 worktree：
+- Claude Code: 使用 EnterWorktree 工具
+- Codex: 使用 git worktree add -b {branch} {path} && cd {path}
+如果创建失败 → 降级为当前目录开发 + 警告
```

### phases/06-implement.md (~2 lines)

```diff
 ### Graph-assisted Debugging
-当遇到难以定位的编译错误或运行时异常时，使用图谱工具追踪调用链
+当遇到难以定位的编译错误或运行时异常时，使用图谱工具追踪调用链。
+如果图谱工具（get_minimal_context/query_graph）不可用，跳过本节，用 Grep 替代。
```

### phases/07-code-review.md (~3 lines)

```diff
 ### Step 2.5: Graph-powered Risk Pre-screening
+如果图谱工具不可用 → 跳过本步，直接进入 Step 3。

 ### Step 3: Invoke requesting-code-review Skill
-调用上游 skill 框架
+- Claude Code: 调用 Skill("superpowers:requesting-code-review")
+- Codex: 直接 Read prompts/review-{role}.md 并执行
```

### phases/08-e2e.md (~2 lines)

```diff
 ### Step 2: Invoke e2e-test Skill
-Skill("e2e-test")
+- Claude Code: Skill("e2e-test")
+- Codex: Read verifiers/e2e.md 并按其 7 阶段执行
```

### phases/09-merge-verify.md (~3 lines)

同 Phase 07/08 的模式：Skill() → 条件分支 + Read 降级。

### phases/02-review.md (~1 line) (C4 修正)

```diff
 ### Step 5: Handle Results
 - Ask: "设计评审发现 {N} 个严重问题，请决定处理方式"
+- Claude Code: AskUserQuestion
+- Codex: 直接输出问题等待回复
```

### phases/08b-verify.md (~2 lines) (C3 修正)

```diff
-- 修复成本 >> 当前任务范围 → 走 e2e-real-data-validation.md §No-bypass 的 AskUserQuestion 兜底
+- 修复成本 >> 当前任务范围 → 走 e2e-real-data-validation.md §No-bypass 的兜底
+（Claude Code: AskUserQuestion；Codex: 直接提问等待回复）

-- 是否触发 No-bypass AskUserQuestion 兜底
+- 是否触发 No-bypass 兜底（AskUserQuestion 或直接提问）
```

### phases/12-submit-learnings.md (~2 lines) (C3 修正 + C5 注记)

```diff
-按 CLAUDE.md §提交前强制门禁，push 前必须 `AskUserQuestion`：
+按 CLAUDE.md §提交前强制门禁，push 前必须用户确认：
+（Claude Code: AskUserQuestion；Codex: 直接输出等待回复）
```

> **C5 注记**：Phase 12 行 92 的 `Co-Authored-By: Claude <noreply@anthropic.com>` 是硬编码，未使用 `{{config.commit.co_author}}`。建议在本次适配中一并修复为 config 占位符。

### phases/10-commit.md (~4 lines)

```diff
-调用 `AskUserQuestion`，展示给用户
+展示给用户以下信息，等待用户明确回复"提交"后才执行 git commit：
+- Claude Code: 使用 AskUserQuestion 工具
+- Codex: 直接输出问题，等待用户下一条消息
 用户沉默 = 必须再次询问，禁止自主推进。
```

### 无需改动的文件

- phases/01-design.md — 无专有工具
- phases/03-test-doc.md — 纯 Read/Write/Grep
- phases/04-plan.md — 图谱降级已在 Phase 06 统一处理
- phases/11-update.md — 文本式用户交互，无 AskUserQuestion 工具调用
- 全部 verifiers/*.md、patterns/**/*.md、helpers/*.md、prompts/*.md — 无专有工具

## What Does NOT Change

- Claude Code 入口 SKILL.md — 零改动
- commands/*.md — 零改动（仅 Codex 不使用）
- 安装脚本 install.sh/install.ps1 — 零改动（Claude Code 安装路径）
- verifiers/、patterns/、helpers/、prompts/ — 零改动
- state/learnings.md、state/metrics.md — 零改动
- .dev-flow/config.md schema — 零改动（两平台共用）

## Scope Summary

| 类别 | 文件 | 行数 |
|------|------|------|
| 新增 codex/SKILL.md | 1 | ~200 |
| 新增 codex/references/platform-tools.md | 1 | ~50 |
| 新增 codex/.codex-plugin/plugin.json | 1 | ~25 |
| 新增 scripts/sync-to-codex-plugin.sh | 1 | ~120 |
| 改动 phases/_common.md | 1 | ~8 |
| 改动 phases/02-review.md | 1 | ~1 |
| 改动 phases/05-worktree.md | 1 | ~15 |
| 改动 phases/06-implement.md | 1 | ~2 |
| 改动 phases/07-code-review.md | 1 | ~3 |
| 改动 phases/08-e2e.md | 1 | ~2 |
| 改动 phases/08b-verify.md | 1 | ~2 |
| 改动 phases/09-merge-verify.md | 1 | ~3 |
| 改动 phases/10-commit.md | 1 | ~4 |
| 改动 phases/12-submit-learnings.md | 1 | ~2 |
| **合计** | **14 个文件** | **~437 行** |

## Test Plan

### Codex CLI 本地验证

| # | 场景 | 验证点 |
|---|------|--------|
| T1 | `/dev-flow:quick` 小改动 | SKILL.md 加载 → config 注入 → Phase 06 → Phase 10 提交确认 |
| T2 | 自然语言 "帮我修个 bug" | 路由到 quick 通道 → 同上 |
| T3 | 4 专家并行审查 | spawn_agent × 4 → 聚合 → Critical 自动修复 |

### Codex App 沙箱验证

| # | 场景 | 验证点 |
|---|------|--------|
| T4 | workspace-write 沙箱 | 环境检测 → 跳过 worktree → handoff 模式 |
| T5 | Full access 沙箱 | 环境检测 → 跳过创建 → 完整 finishing |

### 回归验证

- 共享文件改动后所有 phase 在 Claude Code 中正常工作
- `git diff` 确认改动仅限预期的 ~34 行

## Future Considerations

- 如果 dev-flow 增加新的 phase，只需检查是否有专有工具调用，有则加条件分支
- 如果 Codex 未来支持斜杠命令，可考虑 commands/ 共享
- 如果需要支持 Copilot CLI，同模式新增 copilot/ 入口层

## Expert Review Record (2026-05-13)

4 专家并行审查，发现 9 项，已全部修正到本文档：

| ID | 级别 | 发现 | 修正位置 |
|----|------|------|----------|
| C1 | Critical | Agent/Skill 翻译机制不明确，Codex agent 读 phase 时不知道替换工具名 | §1 新增 §0b 全局工具替换规则 |
| C2 | Minor | plugin.json `"skills": "./"` 需实测确认 | §1 差异表后加注记 |
| C3 | Critical | 遗漏 phases/08b-verify.md 和 phases/12-submit-learnings.md 的 AskUserQuestion | §Shared File Changes 新增两文件 |
| C4 | Important | phases/02-review.md 隐式 AskUserQuestion 未覆盖 | §Shared File Changes 新增 |
| C5 | Minor | Phase 12 Co-Authored-By: Claude 硬编码 | §Shared File Changes Phase 12 段加注记 |
| C6 | Critical | Phase 05 Step 0 引用 `codex/references/platform-tools.md` 路径在两平台都不存在 | §Shared File Changes Phase 05 改为内联 3 条 git 命令 |
| C7 | Important | sync 排除列表缺 `/docs/` | §4 排除列表新增 |
| C8 | Important | codex/SKILL.md 用源码路径而非打包路径 | §1 结构 §0 路径已改为 `references/platform-tools.md` |
| C9 | Minor | config.example.md 打包包含确认 | §4 排除列表后加包含确认说明 |
