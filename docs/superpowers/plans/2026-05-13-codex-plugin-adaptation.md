# Codex Plugin Adaptation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make dev-flow work as a Codex CLI/App plugin with full 13-phase parity.

**Architecture:** Dual-entry + shared content. New `codex/` directory holds Codex-specific entry files (SKILL.md, platform-tools.md, plugin.json). Shared phase files get minimal conditional branches. A sync script packages everything for Codex marketplace.

**Tech Stack:** Markdown instructions, JSON manifest, Bash sync script. No executable code.

**Spec:** `docs/superpowers/specs/2026-05-13-codex-plugin-adaptation-design.md`

---

## File Structure

| File | Action | Responsibility |
|------|--------|---------------|
| `codex/.codex-plugin/plugin.json` | Create | Codex plugin registration |
| `codex/references/platform-tools.md` | Create | Tool mapping + env detection + degradation rules |
| `codex/SKILL.md` | Create | Codex main orchestrator (absorbs SKILL.md + 16 commands) |
| `phases/_common.md` | Modify | AskUserQuestion/Skill → conditional branch |
| `phases/02-review.md` | Modify | Implicit AskUserQuestion → conditional |
| `phases/05-worktree.md` | Modify | EnterWorktree → conditional + inline env detection |
| `phases/06-implement.md` | Modify | Graph tools → availability check |
| `phases/07-code-review.md` | Modify | Skill() + graph → conditional |
| `phases/08-e2e.md` | Modify | Skill() → conditional |
| `phases/08b-verify.md` | Modify | AskUserQuestion → conditional |
| `phases/09-merge-verify.md` | Modify | Skill() + AskUserQuestion → conditional |
| `phases/10-commit.md` | Modify | AskUserQuestion → conditional |
| `phases/12-submit-learnings.md` | Modify | AskUserQuestion → conditional |
| `scripts/sync-to-codex-plugin.sh` | Create | Package and publish to Codex plugin repo |

---

## Group A: Codex-Only Files (zero regression risk)

### Task 1: Create plugin.json

**Files:**
- Create: `codex/.codex-plugin/plugin.json`

- [ ] **Step 1: Create directory and file**

```bash
mkdir -p codex/.codex-plugin
```

- [ ] **Step 2: Write plugin.json**

Write `codex/.codex-plugin/plugin.json`:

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
    "dev-flow",
    "workflow",
    "design",
    "code-review",
    "e2e",
    "commit",
    "development-pipeline"
  ],
  "skills": "./",
  "interface": {
    "displayName": "Dev-Flow",
    "shortDescription": "Orchestrated dev workflow from design to commit",
    "longDescription": "13-phase development pipeline with quality gates, parallel expert review, E2E testing, and atomic commits. Adapts to any tech stack via .dev-flow/config.md.",
    "category": "Coding",
    "capabilities": [
      "Interactive",
      "Read",
      "Write"
    ],
    "defaultPrompt": [
      "I want to build a new feature",
      "帮我开发一个新功能",
      "修个 bug"
    ]
  }
}
```

- [ ] **Step 3: Verify JSON is valid**

Run: `python3 -c "import json; json.load(open('codex/.codex-plugin/plugin.json')); print('OK')"` or manual inspection.

- [ ] **Step 4: Commit**

```bash
git add codex/.codex-plugin/plugin.json
git commit -m "feat(codex): add Codex plugin manifest"
```

---

### Task 2: Create platform-tools.md

**Files:**
- Create: `codex/references/platform-tools.md`

- [ ] **Step 1: Create directory**

```bash
mkdir -p codex/references
```

- [ ] **Step 2: Write platform-tools.md**

Write `codex/references/platform-tools.md`:

```markdown
# Codex Platform Tools Reference

> dev-flow Codex 适配层的工具映射、环境检测和降级规则。
> 由 codex/SKILL.md §0 加载，在整个会话期间有效。

## 工具映射表

Skills 中使用 Claude Code 工具名时，Codex 使用对应等效工具：

| Claude Code | Codex CLI | 说明 |
|-------------|-----------|------|
| `Skill("name")` | 直接 Read skill 文件路径并执行 | Codex 原生加载 skill |
| `Agent(type, prompt)` | `spawn_agent(prompt)` | 需 multi_agent=true |
| 多个 `Agent()` 并行 | 多个 `spawn_agent()` 调用 | 同上 |
| Agent 返回结果 | `wait_agent` | 等待子 agent 完成 |
| `TodoWrite` | `update_plan` | 任务追踪 |
| `AskUserQuestion` | 直接输出问题，等待用户下一条消息回复 | 无专属工具 |
| `EnterWorktree` | `git worktree add -b {branch} {path} && cd {path}` | 直接 git 命令 |
| `ExitWorktree` | `cd` 回主目录 + `git worktree remove` | 同上 |
| `Read`, `Write`, `Edit` | 原生文件工具 | 等价 |
| `Bash` | 原生 shell 工具 | 等价 |
| `Glob`, `Grep` | 原生搜索工具 | 等价 |

## 环境检测（Worktree / 沙箱）

运行以下三条只读 git 命令检测当前环境：

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

| Linked Worktree? | Detached HEAD? | 环境 | 行为 |
|---|---|---|---|
| No | No | 正常（Codex CLI / Claude Code） | 完整 worktree 创建流程 |
| Yes | Yes | Codex App 沙箱（workspace-write） | 跳过创建，handoff 模式 |
| Yes | No | Codex App 全权限 / 手动 worktree | 跳过创建，完整 finishing |
| No | Yes | 异常（手动 detached HEAD） | 创建 worktree，发出警告 |

## MCP 图谱工具降级

当 `get_minimal_context` / `query_graph` / `detect_changes` / `get_impact_radius` 等 MCP 图谱工具不可用时：

→ 跳过图谱辅助步骤，用 `Grep` 替代调用链追踪。

Phase 文件中已内含此降级模式（"如果图谱工具不可用，跳过本节"）。

## Multi-Agent 配置

4 专家并行审查需要 Codex multi-agent 支持。

用户需在 `~/.codex/config.toml` 添加：

```toml
[features]
multi_agent = true
```

**未配置时**：4 专家并行审查 → 降级为串行逐个执行（功能不丢，速度变慢）。

## Codex App Finishing

当沙箱阻止 branch/push 操作（detached HEAD in externally managed worktree），agent 应：

1. 确保所有工作已 stage + commit
2. 输出 handoff 信息给用户：
   - 建议的 branch name
   - 建议的 commit message
   - 建议通过 App 的 "Create branch" 或 "Hand off to local" 完成
3. 不尝试 `git checkout -b` 或 `git push`
```

- [ ] **Step 3: Verify file references are correct**

确认 `references/platform-tools.md` 不引用 `codex/` 前缀路径（打包后无此前缀）。

- [ ] **Step 4: Commit**

```bash
git add codex/references/platform-tools.md
git commit -m "feat(codex): add platform tools mapping and env detection"
```

---

### Task 3: Create codex/SKILL.md

**Files:**
- Create: `codex/SKILL.md`

- [ ] **Step 1: Write codex/SKILL.md**

Write `codex/SKILL.md`（~200 行，合并 SKILL.md + 16 commands 路由）：

```markdown
---
name: "dev-flow"
description: "Use when starting a non-trivial development task. Routes by complexity: quick (1-3 files) / standard (4-15 files) / full (16+ files). Triggers: 'dev-flow', '/dev-flow:*', 'orchestrated dev workflow', '从设计开始', '完整流程', '新功能', '新模块', '修 bug', 'code review', '跑测试', '提交代码', 'start design', 'implement feature', 'bug fix'. Skip for: single-line fixes, doc-only changes, exploration questions."
version: "1.2.0"
---

# Dev-Flow: Codex Edition

> 使用 `/dev-flow:{phase}` 或自然语言触发对应阶段。13 个 phase，通过 flow-state 文件追踪进度。
> dev-flow v1.2 起为通用插件：项目通过 `.dev-flow/config.md` 注入差异，本体不绑定具体技术栈。

## §0 平台检测

Read `references/platform-tools.md`，获取工具映射表和环境检测规则。

## §0b 全局工具替换规则

**在整个 dev-flow 会话期间，读取 phase 文件时自动映射工具名：**

| Phase 文件中写 | Codex 实际使用 |
|---------------|---------------|
| `Agent()` | `spawn_agent()` |
| `Skill("name")` | Read 对应文件路径并执行其指令 |
| `AskUserQuestion` | 直接输出问题，等待用户下一条消息回复 |
| `EnterWorktree` | `git worktree add -b {branch} {path} && cd {path}` |
| `ExitWorktree` | `cd` 回主目录 + `git worktree remove` |
| `TodoWrite` | `update_plan` |

此规则在整个 dev-flow 会话期间持续有效。

## §1 项目配置加载（启动时第一步）

任何 dev-flow 触发时，**第一步必须**：

1. `Read .dev-flow/config.md`（项目根目录）
2. 解析 frontmatter（YAML）为变量字典 `config`
3. 后续 Read phase / prompt 文件时，遇 `{{config.path.to.value}}` 占位符 → 用 config 替换
4. 缓存解析结果，整个会话期内有效

### 配置缺失处理

| 情况 | 行为 |
|------|------|
| `.dev-flow/config.md` 不存在 | 引导用户复制 `.dev-flow.config.example.md` 修改 |
| 必填字段缺失（project / stack / build / paths） | 列出缺失字段，直接询问用户 |
| 占位符引用未定义字段 | 警告 + 用 `<MISSING:foo.bar>` 替换继续 |

完整 schema 见 `.dev-flow.config.example.md`。

## §2 触发路由

### 自然语言触发词映射

从用户消息中提取意图，路由到对应流程：

| 用户说 / 意图 | 路由到 |
|----------------|--------|
| "新功能" / "从设计开始" / "完整流程" / "大改动" | **full** 通道 |
| "新模块" / "标准开发" / "开发一个功能" | **standard** 通道 |
| "修个 bug" / "加字段" / "小改动" / "调验证" | **quick** 通道 |
| "审查代码" / "code review" | Phase 07 |
| "跑 E2E" / "跑测试" | Phase 08 |
| "提交" / "commit" | Phase 10 |
| "设计" / "需求梳理" | Phase 01 |
| "评审设计" | Phase 02 |
| "写测试文档" | Phase 03 |
| "做计划" / "plan" | Phase 04 |
| "建 worktree" | Phase 05 |
| "实现" / "implement" | Phase 06 |
| "合并验证" | Phase 09 |
| "更新 dev-flow" | Phase 11 |
| "提交学习数据" | Phase 12 |

### 显式 `/dev-flow:*` 入口

用户输入包含 `/dev-flow:` 前缀时，解析冒号后的词为阶段名：

| 输入 | 路由到 |
|------|--------|
| `/dev-flow` | 无参行为（§5） |
| `/dev-flow:quick` | quick 通道 |
| `/dev-flow:standard` | standard 通道 |
| `/dev-flow:full` | full 通道 |
| `/dev-flow:design {参数}` | Phase 01，参数作为需求描述 |
| `/dev-flow:review` | Phase 02 |
| `/dev-flow:test-doc` | Phase 03 |
| `/dev-flow:plan` | Phase 04 |
| `/dev-flow:worktree` | Phase 05 |
| `/dev-flow:implement` | Phase 06 |
| `/dev-flow:code-review` | Phase 07 |
| `/dev-flow:e2e` | Phase 08 |
| `/dev-flow:verify` | Phase 08b |
| `/dev-flow:merge-verify` | Phase 09 |
| `/dev-flow:commit` | Phase 10 |
| `/dev-flow:update` | Phase 11 |
| `/dev-flow:submit-learnings` | Phase 12 |

## §3 三档预设路由

| 预设 | 适用 | 跑哪些 Phase | 入口 |
|------|------|------------|------|
| **quick** | S：1-3 文件 / 已知模式 | 06 → 07 → 10 | `/dev-flow:quick` 或自然语言 |
| **standard** | M：4-15 文件 / 1-2 模块 | 01 → 04 → 05 → 06 → 07 → 08 → 08b → 09 → 10 | `/dev-flow:standard` 或自然语言 |
| **full** | L：16+ 文件 / 3+ 模块 | 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 08b → 09 → 10 | `/dev-flow:full` 或自然语言 |

不确定时倾向 standard；quick 范围超限（>3 文件）→ 切 standard。

## §4 执行流程

1. **加载项目配置** — Read `.dev-flow/config.md` → 缓存 config
2. **解析参数** — 从用户消息提取阶段名和参数
3. **无参检测** — 没有阶段名 → 执行 §5 无参行为
4. **查找/创建 flow-state**：
   - 扫描 `{{config.paths.plan_dir}}*-flow-state.md`
   - 找到未完成 → 继续；design 阶段且无活跃 → 创建新；其他阶段且找不到 → 提示先 design
5. **前置检查** — 验证前置阶段 = `completed`（code-review 除外）
6. **加载 phase 文件** — Read `phases/{NN}-{phase}.md`，按指令执行；占位符替换；工具名按 §0b 映射
7. **加载 prompt 模板** — 按 phase 需要 Read `prompts/*`（同样替换占位符）
8. **执行阶段任务** — 严格按 phase 文件步骤
9. **更新 flow-state** — 完成时调用 `phases/_common.md §update-flow-state`
10. **提示下一步** — 输出本阶段完成 + 下一步建议

## §5 无参调用行为

用户输入 `/dev-flow` 不带阶段参数，或消息仅匹配 "dev-flow" 而无具体意图时：

1. **扫描活跃 flow-state**：`Glob {{config.paths.plan_dir}}*-flow-state.md`
2. 有活跃 flow-state → 输出进度概览（已完成 / 进行中 / 待办 phase）
3. 无活跃 → 输出可用操作清单
4. 询问用户意图

## §6 内置能力库

dev-flow 不依赖外部项目级 skill，所有能力内嵌：

| 类别 | 路径 | 内容 |
|------|------|------|
| Verifiers（主动验证） | `verifiers/` | build / quality-gate / schema-preflight / e2e |
| Patterns（按 stack 启用） | `patterns/` | orm/mybatis · frontend/vue2-element · backend/ruoyi-error · language/jdk8-compat · workflow/{fullstack-module,coding-standards} |
| Helpers（工具） | `helpers/` | module-nav · db-query · e2e-playwright-patterns |

按 `{{config.stack.*}}` + `{{config.patterns_enabled}}` 启用对应内容。

## §7 上游 Skill 依赖（可选增强）

如下 plugin skill 可用时，dev-flow 自动委托（不可用时降级为本地实现）：

- `superpowers:verification-before-completion` — phase Gate 验证
- `superpowers:writing-plans` — phase 04 plan 起草
- `superpowers:requesting-code-review` — phase 02/07/09 评审调度
- `superpowers:using-git-worktrees` — phase 05 worktree 创建
- `superpowers:systematic-debugging` — 错误兜底

### 降级规则

当上游 skill 不可用时：
- Gate 验证 → 按 phase 文件 §Gates 段手工逐项检查
- Plan 起草 → 直接 Read `prompts/plan-template.md` 并按模板产出
- Code Review → 直接 Read `prompts/review-{role}.md` 并执行
- Worktree → 直接 `git worktree add`（跳过 skill 的安全检查）
- Debugging → 按 phase 文件 Error Handling 段处理

## §8 特殊规则

- `/dev-flow:code-review` 任意阶段触发，不要求前置
- `/dev-flow:design` 总是创建新 flow-state（新任务）
- 阶段依赖不满足 → 提示先做缺失阶段
- 用户坚持跳过 → 标记 skipped 后继续

## §9 详细规则索引（按需 Read）

| 主题 | 路径 |
|------|------|
| 无人值守模式 / 质量门控 / 错误处理 | `references/auto-mode.md` |
| 学习数据 / 度量 / PR 提交流程 | `references/learning-pipeline.md` |
| Phase 共享步骤（load-learning / capture / update-state / Gate） | `phases/_common.md` |
| 配置文件完整 schema | `.dev-flow.config.example.md` |
| Codex 工具映射 / 环境检测 / 降级规则 | `references/platform-tools.md` |

## 版本

当前：1.2.0（2026-05-10 通用化重构 + Codex 适配）
```

- [ ] **Step 2: Verify all path references use packaged paths (no `codex/` prefix)**

检查 SKILL.md 中所有文件引用：
- `references/platform-tools.md` ✅（打包后路径）
- `phases/{NN}-{phase}.md` ✅（共享）
- `prompts/*` ✅（共享）
- `verifiers/*` ✅（共享）
- `.dev-flow/config.md` ✅（项目侧）

- [ ] **Step 3: Verify trigger routing table covers all 16 commands**

对比 `commands/*.md` 列表，确认 §2 路由表覆盖全部 16 个命令。

- [ ] **Step 4: Commit**

```bash
git add codex/SKILL.md
git commit -m "feat(codex): add Codex main orchestrator SKILL.md"
```

---

## Group B: Shared File Modifications (requires regression check)

### Task 4: Modify phases/_common.md

**Files:**
- Modify: `phases/_common.md`

- [ ] **Step 1: Edit §gate-verification**

Find the paragraph starting "调用方式：传入本 phase 的 Gate 清单，让该 skill 执行" and replace with:

```markdown
调用方式：传入本 phase 的 Gate 清单：
- 如果 Skill 工具可用：调用 Skill("superpowers:verification-before-completion")
- 否则：直接按下方 Gate 清单逐项执行验证命令
```

Keep the rest of §gate-verification unchanged.

- [ ] **Step 2: Edit §error-handling-pattern**

Find the line `| 不可恢复 | AskUserQuestion 暂停 |` and replace with:

```markdown
| 不可恢复 | 输出问题暂停等待用户回复（Claude Code: AskUserQuestion；Codex: 直接提问） |
```

- [ ] **Step 3: Edit §update-flow-state**

Find the line containing `AskUserQuestion` in the failed flow-state template (`- next_action:` line) and replace:

```markdown
- next_action: {重试 / Stop-and-replan / 输出问题等待用户回复}
```

- [ ] **Step 4: Verify changes don't break Claude Code behavior**

Read the modified file. All changes are additive/conditional — Claude Code still follows the "Skill 工具可用" branch.

- [ ] **Step 5: Commit**

```bash
git add phases/_common.md
git commit -m "feat(codex): add conditional branches to _common.md gate/error handling"
```

---

### Task 5: Modify phases/02-review.md

**Files:**
- Modify: `phases/02-review.md`

- [ ] **Step 1: Edit Step 5 Critical escalation**

Find the Critical escalation block containing `Ask: "设计评审发现 {N} 个严重问题，请决定处理方式"` and the line `Wait for user response before proceeding`. Add after "Ask:":

```markdown
（Claude Code: AskUserQuestion；Codex: 直接输出问题等待回复）
```

- [ ] **Step 2: Commit**

```bash
git add phases/02-review.md
git commit -m "feat(codex): add AskUserQuestion conditional to Phase 02 review"
```

---

### Task 6: Modify phases/05-worktree.md

**Files:**
- Modify: `phases/05-worktree.md`

- [ ] **Step 1: Add Step 0 before Step 1**

Insert before `### Step 1: Generate Branch Name`:

```markdown
### Step 0: 环境检测

运行以下三条只读 git 命令检测当前环境：

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

| 条件 | 含义 | 行为 |
|------|------|------|
| `GIT_DIR == GIT_COMMON` && `BRANCH` 存在 | 正常仓库 | 继续 Step 1 创建 worktree |
| `GIT_DIR != GIT_COMMON` && `BRANCH` 存在 | 已在 linked worktree | 跳过创建，直接 Step 3 环境初始化 |
| `GIT_DIR != GIT_COMMON` && `BRANCH` 为空 | Codex App 沙箱 / detached HEAD | 跳过创建，handoff 模式，环境初始化后报告 |
| `GIT_DIR == GIT_COMMON` && `BRANCH` 为空 | 异常 detached HEAD | 创建 worktree，发出警告 |
```

- [ ] **Step 2: Edit Step 2 (Create Worktree)**

Find `### Step 2: Create Worktree` and the line `使用 \`EnterWorktree\` 工具创建，切换到新 worktree`. Replace with:

```markdown
1. 分支名: feature/{YYYYMMDD}-{short-description}
2. 目录: `{{config.paths.worktree_root}}{branch-name}`
3. 创建 worktree：
   - Claude Code: 使用 `EnterWorktree` 工具
   - Codex: 使用 `git worktree add -b {branch} {path} && cd {path}`
4. 如果创建失败 → 降级为当前目录开发 + 警告
```

- [ ] **Step 3: Commit**

```bash
git add phases/05-worktree.md
git commit -m "feat(codex): add env detection + EnterWorktree conditional to Phase 05"
```

---

### Task 7: Modify phases/06-implement.md

**Files:**
- Modify: `phases/06-implement.md`

- [ ] **Step 1: Edit Graph-assisted Debugging section**

Find the line `当遇到难以定位的编译错误或运行时异常时，使用图谱工具追踪调用链：` and add after it:

```markdown
如果图谱工具（get_minimal_context / query_graph）不可用，跳过本节，用 Grep 替代追踪调用链。
```

- [ ] **Step 2: Commit**

```bash
git add phases/06-implement.md
git commit -m "feat(codex): add graph tools availability check to Phase 06"
```

---

### Task 8: Modify phases/07-code-review.md

**Files:**
- Modify: `phases/07-code-review.md`

- [ ] **Step 1: Edit Step 2.5 Graph Pre-screening**

Find `### Step 2.5: Graph-powered Risk Pre-screening` and add after the description paragraph:

```markdown
如果图谱工具（get_minimal_context / detect_changes / get_impact_radius / query_graph）不可用，跳过本步，直接进入 Step 3。
```

- [ ] **Step 2: Edit Step 3 Skill invocation**

Find the block starting `### Step 3: Invoke requesting-code-review Skill` and `**调用上游 skill 框架**`. Replace with:

```markdown
**调用方式**：
- Claude Code: 调用 Skill("superpowers:requesting-code-review")
- Codex: 直接 Read `prompts/review-{role}.md` 并按其指令执行

按以下约束执行：
```

Keep the numbered list unchanged.

- [ ] **Step 3: Commit**

```bash
git add phases/07-code-review.md
git commit -m "feat(codex): add graph/Skill conditional to Phase 07 code review"
```

---

### Task 9: Modify phases/08-e2e.md

**Files:**
- Modify: `phases/08-e2e.md`

- [ ] **Step 1: Edit Step 2 Skill invocation**

Find `### Step 2: Invoke e2e-test Skill` and the line `Skill("e2e-test")，附加以下约束：`. Replace with:

```markdown
**调用 e2e-test 能力**：
- Claude Code: Skill("e2e-test")
- Codex: Read `verifiers/e2e.md` 并按其 7 阶段执行

附加以下约束：
```

Keep the numbered list unchanged.

- [ ] **Step 2: Commit**

```bash
git add phases/08-e2e.md
git commit -m "feat(codex): add Skill conditional to Phase 08 e2e"
```

---

### Task 10: Modify phases/08b-verify.md

**Files:**
- Modify: `phases/08b-verify.md`

- [ ] **Step 1: Edit AskUserQuestion references (2 locations)**

Location 1 — Find the line:
```
- 修复成本 >> 当前任务范围 → 走 e2e-real-data-validation.md §No-bypass 的 AskUserQuestion 兜底
```
Replace with:
```
- 修复成本 >> 当前任务范围 → 走 e2e-real-data-validation.md §No-bypass 的兜底（Claude Code: AskUserQuestion；Codex: 直接提问等待回复）
```

Location 2 — Find the line:
```
- 是否触发 No-bypass AskUserQuestion 兜底
```
Replace with:
```
- 是否触发 No-bypass 兜底（AskUserQuestion 或直接提问）
```

- [ ] **Step 2: Commit**

```bash
git add phases/08b-verify.md
git commit -m "feat(codex): add AskUserQuestion conditional to Phase 08b verify"
```

---

### Task 11: Modify phases/09-merge-verify.md

**Files:**
- Modify: `phases/09-merge-verify.md`

- [ ] **Step 1: Edit Skill invocation**

Find `### Step 4: Post-Merge E2E` and the block `Skill("e2e-test")，附加以下约束：`. Replace with:

```markdown
**调用 e2e-test 能力**：
- Claude Code: Skill("e2e-test")
- Codex: Read `verifiers/e2e.md` 并按其 7 阶段执行

附加以下约束：
```

- [ ] **Step 2: Edit AskUserQuestion references**

Find `3 轮后仍有 Critical → 暂停，AskUserQuestion。` and replace with:
```
3 轮后仍有 Critical → 暂停，输出问题等待用户决定（Claude Code: AskUserQuestion；Codex: 直接提问）。
```

Find `3 轮后仍 Critical → escalate to user (AskUserQuestion)` and replace with:
```
3 轮后仍 Critical → escalate to user（Claude Code: AskUserQuestion；Codex: 直接提问）
```

- [ ] **Step 3: Commit**

```bash
git add phases/09-merge-verify.md
git commit -m "feat(codex): add Skill/AskUserQuestion conditionals to Phase 09"
```

---

### Task 12: Modify phases/10-commit.md

**Files:**
- Modify: `phases/10-commit.md`

- [ ] **Step 1: Edit Step 1.5 user confirmation**

Find `4. **AskUserQuestion 等用户确认** ← 本步必做，缺失即视为违规` and replace with:
```
4. **等待用户确认** ← 本步必做，缺失即视为违规
   （Claude Code: AskUserQuestion；Codex: 直接输出等待回复）
```

Find `**执行**：调用 \`AskUserQuestion\`，展示给用户：` and replace with:
```
**执行**：展示给用户以下信息，等待明确回复"提交"后才执行 git commit：
（Claude Code: 使用 AskUserQuestion 工具；Codex: 直接输出问题，等待用户下一条消息）
```

- [ ] **Step 2: Edit Step 6 push confirmation**

Find `- 调用 \`AskUserQuestion\`：\`是否执行 push?\` (\`push\` / \`稍后\`)` and replace with:
```
- 询问用户"是否执行 push?"（Claude Code: AskUserQuestion；Codex: 直接输出等待回复）
```

- [ ] **Step 3: Commit**

```bash
git add phases/10-commit.md
git commit -m "feat(codex): add AskUserQuestion conditionals to Phase 10 commit"
```

---

### Task 13: Modify phases/12-submit-learnings.md

**Files:**
- Modify: `phases/12-submit-learnings.md`

- [ ] **Step 1: Edit AskUserQuestion reference**

Find `按 CLAUDE.md §提交前强制门禁，push 前必须 \`AskUserQuestion\`：` and replace with:
```
按 CLAUDE.md §提交前强制门禁，push 前必须用户确认：
（Claude Code: AskUserQuestion；Codex: 直接输出等待回复）
```

- [ ] **Step 2: (Optional) Fix Co-Authored-By hardcode**

Find `Co-Authored-By: Claude <noreply@anthropic.com>` and replace with:
```
Co-Authored-By: {{config.commit.co_author}}
```

- [ ] **Step 3: Commit**

```bash
git add phases/12-submit-learnings.md
git commit -m "feat(codex): add AskUserQuestion conditional + fix Co-Authored-By in Phase 12"
```

---

## Group C: Build Script

### Task 14: Create sync-to-codex-plugin.sh

**Files:**
- Create: `scripts/sync-to-codex-plugin.sh`

- [ ] **Step 1: Write sync script**

Write `scripts/sync-to-codex-plugin.sh`（~120 行）:

```bash
#!/usr/bin/env bash
#
# sync-to-codex-plugin.sh
#
# Package dev-flow as a Codex plugin:
# 1. Flatten codex/ entry files to plugin root
# 2. Copy shared content (phases, verifiers, etc.)
# 3. Exclude Claude Code-specific files (commands/, CLAUDE.md, etc.)
# 4. Output to a temp directory (or push to plugin repo)
#
# Usage:
#   ./scripts/sync-to-codex-plugin.sh              # package to temp dir
#   ./scripts/sync-to-codex-plugin.sh -n           # dry run
#   ./scripts/sync-to-codex-plugin.sh -o ./dist    # output to specific dir
#
# Requires: bash, rsync, git

set -euo pipefail

# =============================================================================
# Config
# =============================================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SOURCE="$(cd "$SCRIPT_DIR/.." && pwd)"
OUTPUT=""

DRY_RUN=0

usage() {
  sed -n '/^# Usage:/,/^# Requires:/s/^# \{0,1\}//p' "$0"
  exit "${1:-0}"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -n|--dry-run) DRY_RUN=1; shift ;;
    -o|--output)  OUTPUT="$2"; shift 2 ;;
    -h|--help)    usage 0 ;;
    *)            echo "Unknown arg: $1" >&2; usage 2 ;;
  esac
done

# =============================================================================
# Preflight
# =============================================================================

die() { echo "ERROR: $*" >&2; exit 1; }

command -v rsync >/dev/null || die "rsync not found in PATH"
command -v git >/dev/null   || die "git not found in PATH"

[[ -f "$SOURCE/codex/SKILL.md" ]] || die "codex/SKILL.md not found"
[[ -f "$SOURCE/codex/.codex-plugin/plugin.json" ]] || die "codex/.codex-plugin/plugin.json not found"

# =============================================================================
# Prepare output directory
# =============================================================================

CLEANUP_DIR=""
cleanup() {
  if [[ -n "$CLEANUP_DIR" ]]; then
    rm -rf "$CLEANUP_DIR"
  fi
}
trap cleanup EXIT

if [[ -n "$OUTPUT" ]]; then
  DEST="$(cd "$OUTPUT" 2>/dev/null && pwd)" || die "Output directory does not exist: $OUTPUT"
else
  CLEANUP_DIR="$(mktemp -d)"
  DEST="$CLEANUP_DIR/dev-flow"
fi

mkdir -p "$DEST"

# =============================================================================
# Exclude list
# =============================================================================

EXCLUDES=(
  "/.claude/"
  "/.codex/"
  "/.git/"
  "/.gitattributes"
  "/.github/"
  "/.gitignore"
  ".DS_Store"

  "/commands/"
  "/codex/"
  "/docs/"
  "/scripts/sync-to-codex-plugin.sh"
  "/REFACTOR_NOTES.md"
  "/CLAUDE.md"
)

RSYNC_ARGS=(-av --delete --delete-excluded)
for pat in "${EXCLUDES[@]}"; do
  RSYNC_ARGS+=(--exclude="$pat")
done

# =============================================================================
# Step 1: Copy shared content (phases, verifiers, patterns, etc.)
# =============================================================================

echo "=== Syncing shared content ==="
rsync "${RSYNC_ARGS[@]}" "$SOURCE/" "$DEST/"

# =============================================================================
# Step 2: Flatten codex/ entry files to plugin root
# =============================================================================

echo "=== Flattening codex/ entry files ==="

# codex/SKILL.md → root SKILL.md
cp "$SOURCE/codex/SKILL.md" "$DEST/SKILL.md"

# codex/.codex-plugin/ → root .codex-plugin/
mkdir -p "$DEST/.codex-plugin"
cp "$SOURCE/codex/.codex-plugin/plugin.json" "$DEST/.codex-plugin/plugin.json"

# codex/references/platform-tools.md → references/platform-tools.md (merge into existing)
mkdir -p "$DEST/references"
cp "$SOURCE/codex/references/platform-tools.md" "$DEST/references/platform-tools.md"

# =============================================================================
# Step 3: Verify packaged structure
# =============================================================================

echo ""
echo "=== Package structure ==="
find "$DEST" -maxdepth 2 -type f | sed "s|$DEST/||" | sort

echo ""
echo "=== Key file checks ==="
for f in SKILL.md .codex-plugin/plugin.json references/platform-tools.md phases/_common.md phases/01-design.md; do
  if [[ -f "$DEST/$f" ]]; then
    echo "  ✅ $f"
  else
    echo "  ❌ $f MISSING"
  fi
done

echo ""
echo "=== Excluded files (should NOT exist) ==="
for f in commands/ CLAUDE.md codex/ docs/; do
  if [[ -e "$DEST/$f" ]]; then
    echo "  ❌ $f EXISTS (should be excluded)"
  else
    echo "  ✅ $f excluded"
  fi
done

# =============================================================================
# Done
# =============================================================================

echo ""
if [[ $DRY_RUN -eq 1 ]]; then
  echo "Dry run complete. Output at: $DEST"
  echo "Remove with: rm -rf $DEST"
else
  echo "Package complete: $DEST"
  if [[ -n "$CLEANUP_DIR" ]]; then
    echo "(temp directory, will be cleaned on exit)"
    echo "To preserve, re-run with: -o /path/to/output"
  fi
fi
```

- [ ] **Step 2: Make executable**

```bash
chmod +x scripts/sync-to-codex-plugin.sh
```

- [ ] **Step 3: Test dry run**

```bash
./scripts/sync-to-codex-plugin.sh -n
```

Verify output shows:
- ✅ SKILL.md, .codex-plugin/plugin.json, references/platform-tools.md, phases/_common.md
- ✅ commands/, CLAUDE.md, codex/, docs/ excluded
- No ❌ in structure

- [ ] **Step 4: Commit**

```bash
git add scripts/sync-to-codex-plugin.sh
git commit -m "feat(codex): add sync-to-codex-plugin.sh packaging script"
```

---

## Group D: Regression Verification

### Task 15: Verify Claude Code compatibility

- [ ] **Step 1: Check git diff for shared files**

```bash
git diff main -- phases/
```

Verify:
- Only the expected files are changed (9 phase files)
- Changes are additive/conditional (Claude Code path preserved)
- No accidental deletions or path breakage

- [ ] **Step 2: Verify codex/ files don't leak into Claude Code install**

Read `install.sh` or `install.ps1`. Confirm they do NOT copy `codex/` directory to `.claude/skills/dev-flow/`. The install scripts only copy the core skill files.

- [ ] **Step 3: Final diffstat**

```bash
git diff main --stat
```

Expected: ~14 files changed, ~437 lines.

- [ ] **Step 4: Commit (if any fixes needed)**

Only if Step 1-2 revealed issues.

---

## Self-Review Checklist

- [x] **Spec coverage**: Every finding (C1-C9) maps to a task
- [x] **Placeholder scan**: No TBD/TODO/fill-in-later in any step
- [x] **Path consistency**: All paths use packaged format (no `codex/` prefix in runtime references)
- [x] **No regression**: All shared file changes preserve Claude Code behavior via conditional branches
