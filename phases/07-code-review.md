# Phase 07 — Code Review

> Trigger: `/dev-flow:code-review` (manual) or automatic after implementation completes.

## Required Reading

执行本 phase 前必须先 Read 项目级真源：

1. `{{config.project_rules.review_strategy}}` — 动态专家并行（基底 + 技术域 / devops / AI 按 diff）+ Critical/Important/Minor/**Praise** 4 档严重等级 + 最多 3 轮修复循环 + 项目专属检查点
2. 内置 `verifiers/quality-gate.md` — 按 `{{config.stack}}` 启用对应检查（NPE / JDK 兼容 / ORM 规范 / 前端框架陷阱等）

## Preset Routing

| Preset    | Experts dispatched（按 `{skill_base}/helpers/expert-selector.md` 动态选）|
|-----------|------------------------------------------------|
| quick     | 1 view（按 diff 选最相关单一技术域，或 audit） |
| standard  | architect + audit + 技术域（按 diff）+ devops / AI（若 diff 相关且 `ai.enabled`）|
| full      | 全相关专家（基底 + 技术域 + devops + AI）+ Critical 修复后 1 轮抽查 |

## Objective

Expert panel review of implemented code. **按 `{skill_base}/helpers/expert-selector.md` 动态选择专家子集**（基底 architect + audit；技术域 / devops / AI 按 `git diff` 与 `config.ai.enabled`），并行 dispatch、聚合 findings、auto-fix or escalate.

## Pre-conditions

- Phase 6 (implement) completed — code changes exist in worktree
- Design document available for reference

## Trigger Modes

| Trigger | Scope | Experts（selector 决定具体子集）|
|---------|-------|---------|
| Auto (after implement) | `code` | architect + audit + 按 diff 的技术域 / devops / AI |
| Manual `--scope=design` | `design` | audit + architect + database |
| Manual `--scope=full` | `full` | 全相关专家（含 AI，若 `ai.enabled`）|
| Manual without `--scope` | `full` | 全相关专家（含 AI，若 `ai.enabled`）|

## Step-by-Step Instructions

### Step 0: Load Learning Context
> 详见 `phases/_common.md §load-learning`

Read `.dev-flow/learnings.md` from the project root. Extract learnings relevant to this phase and use them as additional context:
- Known pitfalls for this phase
- Historical failure patterns
- Template optimizations already applied

If learnings.md has relevant entries for this phase, acknowledge them before proceeding.

### Step 1: Get Git Diff

```bash
git log --oneline -20  # identify base SHA
git diff {base_sha}...HEAD
```

### Step 2: Load Review Templates

Read `{skill_base}/helpers/expert-selector.md`，按 Phase 07 矩阵 + `git diff` 确定专家子集，再 Read 选中的每个 `prompts/review-{role}.md`：
- 固定基底：`review-architect.md` + `review-audit.md`
- 技术域（按 diff）：`review-backend.md` / `review-frontend.md` / `review-database.md`
- 运维（diff 含部署/配置/迁移）：`review-devops.md`
- AI（`config.ai.enabled: true` 且 diff 相关）：`review-ai-architect.md` / `review-ai-application.md` / `review-ai-deployment.md`

### Step 2.5: Graph-powered Risk Pre-screening（专家审查前置）

**在 dispatch 专家之前**，用图谱工具快速定位高风险区域，作为专家审查的优先上下文。如果图谱工具（get_minimal_context / detect_changes / get_impact_radius / query_graph）不可用，跳过本步，直接进入 Step 3。

```
get_minimal_context(task="code review for recent changes")
detect_changes()
get_impact_radius(files=["{changed files from Step 1}"])
query_graph(pattern="tests_for", node="{high-risk functions from detect_changes}")
```

**产出**（记录到 flow-state，传入 Step 3 的专家 Agent）：
- 高风险函数列表（risk_score > threshold）
- 爆炸半径：本次改动波及的文件列表
- 测试覆盖缺口：高风险函数中无测试覆盖的部分

**将以上结果附加到每个专家 Agent 的 prompt 头部**：
```
## Graph Pre-screening Context
High-risk functions: {list}
Impact radius: {affected files}
Test coverage gaps: {list}
→ 请优先审查上述高风险区域
```

### Step 3: Parallel Expert Agents（自包含，v2.0）

**调用方式**（按平台）：
- Claude Code: `Agent(subagent_type="general-purpose", prompt=...)`
- Codex: `spawn_agent(prompt=...)`
- Gemini CLI: 子 agent（如可用），否则串行
- Copilot/Cursor: 串行逐个执行

每个专家 Read `prompts/review-{role}.md` 作为审查上下文模板。

```
按以下约束执行：
1. 根据 scope 确定参与专家
2. 并行 dispatch 多个 Agent（每个专家一个）
3. 每个 Agent 接收：
   - 对应的 review context template
   - 设计文档路径
   - git diff 范围
4. 产出格式: Critical / Important / Minor 分级
```

**并行 dispatch 参考**（按 selector 选中的专家，每个一个 Agent）：

```
# 示例：selector 选出 architect + backend + audit（+ ai-application if ai.enabled）
Agent(subagent_type="general-purpose", prompt=review-{role}.md content + design doc + git diff)
```

### Step 4: Aggregate Results

Combine all expert reports by severity: Critical / Important / Minor

### Step 5: Handle Results — Auto-Fix Loop

| Severity | Action |
|----------|--------|
| Critical | Auto-fix → recompile → re-dispatch (max 3 rounds) |
| Important | Auto-fix → mark for re-review |
| Minor | Record, don't block |

**Critical escalation** (after 3 rounds): Present to user, wait for decision（向用户提问：Claude Code: AskUserQuestion；其他: 直接输出等待回复）。

**接收评审意见的反应链（v3.2 起，auto-fix 与人工反馈同构）**：

意见进入修复动作前逐条过六步——READ → 复述（用自己的话）→ **对照代码库验证**（finding 描述的现状真实存在吗）→ 评估（对本代码库技术正确吗）→ 响应 → 实施（一次一条、每条验证）：

- **禁表演式认同**："You're absolutely right! / 好观点！/ 任何感谢"全部省略；正确姿势是直接 `Fixed. <改了什么>`
- **部分理解 = 全停**：多条意见只懂一部分时，先澄清再动（部分理解的条目可能相关，照样会做错）
- **YAGNI 反问**：意见要求"implement properly / 补完整"时，先 grep 实际调用方——没人用就反问"删掉它？"
- **多专家意见冲突时不当和事佬**：先各自对照代码验证，再用技术理由裁决；与既有 ADR 冲突的先停下问人
- **push back 有据**：破坏功能/缺上下文/技术栈不符/架构冲突 → 一句话技术理由顶回，不道歉不长篇

### Step 6: Write Results to Flow-State

Record: scope, experts, rounds, issues found/resolved, final verdict.

### Step 7: Update Flow State

- Phase 7 status: `completed`

### Step 8: Prompt User

```
代码评审完成，建议下一步（preset 感知）:
- quick preset: /dev-flow:commit
- standard/full preset: /dev-flow:e2e
- 无 preset: /dev-flow:e2e
```

### Step 9: Capture Learning

Record to flow-state's learning section:
- Review issues by category (Critical/Important/Minor counts per expert)
- Auto-fix success/failure rate
- Issues that required multiple fix rounds
- False positives from reviewers

Format: `| {date} | {category} | {issue} | {count} | {prevention} |`

## Gate Conditions

- All Critical issues resolved
- All Important issues resolved or deferred
- Code compiles cleanly after fixes


