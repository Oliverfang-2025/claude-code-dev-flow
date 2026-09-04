# Phase 11 — Git Commit

> Trigger: `/dev-flow:commit` or automatic after merge verification completes.

## Objective

Create atomic git commits following the project commit strategy. Split changes into logical commits, include co-author attribution, and present a summary for user review before pushing.

## Pre-conditions

- quick preset: Phase 7 (code-review) completed, working directory is the main workspace, and the user explicitly accepts skipping E2E/merge-verify
- standard/full preset: Phase 9 (e2e) completed — code merged and E2E passed in main workspace
- standard/full preset: all E2E tests pass
- No uncommitted compile errors or test failures
- Working directory is the main workspace (not worktree)

## Step-by-Step Instructions

### Step 1: Check Git Status

List all changed files to understand the full scope:

```bash
git status
git diff --name-status HEAD
```

**Empty diff guard**: If `git diff --name-status HEAD` returns nothing and `git status` shows no uncommitted changes:
- Output: "No changes to commit. Dev-flow may have already committed all changes in previous phases."
- Skip to Step 5 (Output Summary) and exit.

Categorize files by type:
- `.gitignore` changes
- DDL scripts (`{{config.paths.ddl_dir}}`)
- Backend Java files (domain, mapper, service, controller)
- Frontend Vue/JS files (views, API, routes)
- Existing file modifications (integration changes)
- E2E test files
- Documentation files

### Step 1.5: 提交前强制门禁（CLAUDE.md §提交前强制门禁）

按 CLAUDE.md §提交前强制门禁顺序确认四步，**第 4 步是本 phase 的硬性卡点**：

1. **Lint** — 已在前序 phase 通过（implement / code-review）
2. **审查** — 已在前序 phase 通过（07-code-review / 08-merge-verify）
3. **功能验证** — 已在前序 phase 通过（09-e2e / 10-verify）
4. **等待用户确认** ← 本步必做，缺失即视为违规（向用户提问：Claude Code: AskUserQuestion；其他: 直接输出等待回复）

**执行**：展示给用户以下信息，等待用户明确回复"提交"后才执行 git commit（向用户提问：Claude Code: AskUserQuestion；其他: 直接输出问题等待回复）：

- 待 commit 的文件清单（来自 `git diff --name-status HEAD`）
- 计划拆分的 N 个原子 commit 的 message 草稿
- 选项：`提交` / `修改 message` / `中止`

**硬性卡点**：未收到用户明确"提交"答复 → **不得**执行任何 `git commit` 命令；用户沉默 = 必须再次询问，禁止自主推进。

### Step 1.6: pre-commit hook 硬门

`scripts/install.sh` / `install.ps1` 会默认设置 `git config core.hooksPath .githooks` 并安装 dev-flow `pre-commit` hook。提交前必须确认 hook 仍启用：

```bash
git config --get core.hooksPath
```

Layer 3 的提交门槛：
- quick preset：Phase 07 必须为 `completed`
- standard/full preset：Phase 09 必须为 `completed`
- `commit.block_incomplete_phase_commit` 默认 `true`；仅在 hook 误报、紧急热修且已记录负责人/原因时，才允许临时改为 `false`，提交后必须恢复

紧急逃生口仅用于 hook 误报或生产紧急修复：

```bash
DEVFLOW_BYPASS=1 DEVFLOW_BYPASS_REASON="reason + approver" git commit ...
```

使用逃生口时 hook 会写入 `.dev-flow/pre-commit-bypass.log`。提交总结必须说明 bypass 原因，并在后续修复/复盘中消除根因。

### Step 2: Atomic Commit Splitting

Follow the CLAUDE.md commit strategy. Create commits in this order:

#### Commit 1: `.gitignore` cleanup (if needed)

```bash
git add .gitignore
# Remove any tracked files that should now be ignored
git rm --cached {file1} {file2} 2>/dev/null

git commit -m "$(cat <<'EOF'
chore: update .gitignore for {feature-name}

Remove tracked files that should be ignored.

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

#### Commit 2: `feat({module}): new feature core`

按 `{{config.stack.layer_order}}` 定义的层次提交（Java/MyBatis 参考：DDL + Domain + Mapper + Service + Controller）:

```bash
git add \
  {{config.paths.ddl_dir}}*.sql \
  {{config.paths.backend_src}}domain/*.{{config.stack.language_ext}} \
  {{config.paths.orm_mapping}}*.xml \
  {{config.paths.backend_src}}mapper/*.{{config.stack.language_ext}} \
  {{config.paths.backend_src}}service/*.{{config.stack.language_ext}} \
  {{config.paths.backend_src}}service/impl/*.{{config.stack.language_ext}} \
  {{config.paths.backend_src}}controller/*.{{config.stack.language_ext}}

git commit -m "$(cat <<'EOF'
feat({module}): {feature-description} — 核心功能实现

- DDL: 创建 {table_name} 表及相关索引
- Domain: {ClassName} 实体
- Mapper: {ClassName}Mapper 数据访问
- Service: {ClassName}Service 业务逻辑
- Controller: {ClassName}Controller API接口

Flow-ID: {flow-id}

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

#### Commit 3: `feat({module}): frontend pages`

Vue components + API files + routes:

```bash
git add \
  {{config.paths.frontend_api}}*.{{config.stack.frontend_api_ext}} \
  {{config.paths.frontend_src}}**/*.{{config.stack.frontend_ext}} \
  {{config.paths.frontend_router}}*.{{config.stack.frontend_api_ext}}

git commit -m "$(cat <<'EOF'
feat({module}): {feature-description} — 前端页面

- API: {module}接口定义
- Views: {page_name}列表页 + 弹窗组件
- Router: 路由配置

Flow-ID: {flow-id}

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

#### Commit 4: `feat({module}): integration`

Modifications to existing files:

```bash
git add {list of modified existing files}

git commit -m "$(cat <<'EOF'
feat({module}): {feature-description} — 集成联动

- 修改 {file1}: {change description}
- 修改 {file2}: {change description}

Flow-ID: {flow-id}

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

#### Commit 5: `test(e2e): full test suite`

E2E test scripts:

```bash
git add {{config.paths.e2e_dir}}*.{{config.stack.test_ext}}

git commit -m "$(cat <<'EOF'
test(e2e): {feature-description} 全量E2E测试

- {N} test cases: {N_normal} Normal + {N_exception} Exception + {N_boundary} Boundary + {N_chain} Chain
- P0 pass rate: 100%

Flow-ID: {flow-id}

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

#### Commit 6: `docs: design documents` (optional, only if needed)

Only include if design documents should be committed (most are in `PLAN/` which is gitignored).

### Step 3: Each Commit Requirements

Every commit must include:
- **Descriptive message** following conventional commits format
- **Flow-ID reference** linking back to the flow-state file
- **Co-Authored-By**: `Claude <noreply@anthropic.com>`
- **HEREDOC format** for commit message (prevent shell expansion issues)

### Step 4: Update Flow State

Update the flow-state file:
- Phase 11 status: `completed`
- Record all commit SHAs
- Record branch name for push

```
### Phase 11: Commit
- commits created: {N}
- SHAs:
  - {sha1}: chore: .gitignore cleanup
  - {sha2}: feat({module}): new feature core
  - {sha3}: feat({module}): frontend pages
  - {sha4}: feat({module}): integration
  - {sha5}: test(e2e): full test suite
- branch: feature/{branch-name}
```

### Step 4b: 需求池回写建议（启用 requirements_pool 时）

向用户输出以下建议命令（人工确认后执行，agent 不代写）：

```text
向 requirements/{REQ-NNN}/STATUS.md 追加事件：
| {seq} | {时间+TZ} | state | {当前交付状态} | 待验收 | user:{用户} | FLOW_COMPLETED | 0 | {flow-id} |
```

注意：交付状态流转（如 `待验收 → 已修复`）必须人工验收后由人确认登记。

### Step 5: Output Summary

Present the final dev-flow completion summary:

```
============================================================
  Dev-Flow 完成!
============================================================

  设计文档:  PLAN/{YYYYMMDD}_NN_xxx-design.md
  测试文档:  PLAN/{YYYYMMDD}_NN_xxx-test-plan.md
  实施计划:  PLAN/{YYYYMMDD}_NN_xxx-plan.md

  本 flow 裁决账本（Rulings Log，{N} 条）:
    1. {裁了什么} — 代价: {错了的代价}
    2. ...（无裁决则显示"无"）

  Commits:   {sha1}..{shaN} ({N} commits)

  待推送分支: {branch-name} → origin/{branch-name}
  （若配置了 commit.push_target_pattern，则按该模式推送）

  确认推送? 请执行:
    git push origin {branch-name}

============================================================
```

> Gates 接线：若项目启用 gates.push_gate，推送统一走 `bash {skill_base}/scripts/gates/push-verified.sh origin {branch-name}`（先离线门禁后推送）；pre-push hook 兜底拦截受保护分支直推。

### Step 6: 等用户确认 push（不自动执行）

`git push` 是对外可见的 shared-state 动作，禁止在未经用户明确许可的情况下执行。

- 输出 push 命令草稿
- 询问用户"是否执行 push?"（向用户提问：Claude Code: AskUserQuestion；其他: 直接输出等待回复）
- 仅当用户回复 `push` 才真正执行 `git push`

## File Handling Rules

Per CLAUDE.md, the following files must NOT be committed:

| File Type                                        | Action                             |
|--------------------------------------------------|-------------------------------------|
| `output/` directory files                        | `git rm --cached` + ignore          |
| `*.png` in frontend directories                  | Skip (unless `src/assets/` UI resource) |
| `PLAN/` documents                                | Already gitignored, skip            |
| `REVIEW_*.md`                                    | Already gitignored, skip            |
| `.env` / credentials                            | NEVER commit                        |

### Step 7: Auto-Learning Consolidation（自动学习汇总）

提交完成后，执行学习汇总（dev-flow 最重要的自我优化机制）。

#### 7.1 读取 flow-state 中的学习记录

**错误处理**：flow-state 不存在或无 learning 区块 → 跳过本步骤，输出"无学习数据可汇总"。.dev-flow/learnings.md 不存在 → 首次创建（含 header 和 Phase 分区模板）。文件损坏（非 markdown 格式）→ 备份为 .dev-flow/learnings.md.bak 后重新创建。

扫描 flow-state 中每个 Phase 的 learning 区块，提取：
- 编译失败及解决方式
- Review 发现的问题模式
- E2E 失败的根因分类
- 业务逻辑 bug
- 设计文档缺失项

#### 7.2 合并到 .dev-flow/learnings.md

**唯一写入工具**：合并学习条目时必须调用 `scripts/dev_flow_state.py capture-learning`，不得手工编辑 `.dev-flow/learnings.md`：

```bash
python scripts/dev_flow_state.py capture-learning \
  --learnings-file .dev-flow/learnings.md \
  --phase {phase-NN} \
  --experience "{learning}" \
  --trigger "{trigger}" \
  --prevention "{prevention}"
```

该命令会加文件锁、写入前脱敏，并在文件超过 500KB 或跨季度时自动归档到 `learnings.archive-{YYYYMM}.md`。若输出 `WARN: redacted ...`，提交摘要必须说明已脱敏。

**增量去重规则**（严格执行）：

1. **语义比对**：逐条将新经验与已有条目比对
2. **相同语义 = 跳过**：已有条目表达了相同意思 → 不写入
3. **部分重叠 = 合并**：将新信息合并到已有条目
4. **全新内容 = 追加**：与所有已有条目都不重叠 → 追加
5. **冲突内容 = 以新替旧**：新内容与已有矛盾 → 替换旧条目

按 Phase 分区写入 `.dev-flow/learnings.md`：

```
### Design Phase (01)
| 日期 | 经验描述 | 触发场景 | 预防措施 |
| {date} | {learning} | {trigger} | {prevention} |
```

#### 7.3 模板优化建议（输出文本，不修改文件）

> ⚠️ v1.2 起去除"自修改 skill 文件"行为。改为只输出建议，由用户决定是否提 PR。

检查 learnings.md 中的常见问题模式（≥3 次）：

```
如果某一类问题累计出现 ≥ 3 次:
  1. 输出建议文本到 learnings.md 的"模板优化建议（待用户提 PR）"区
  2. 不再自动修改 prompts/* 任何文件
  3. 由用户审视后通过 PR 流程更新模板
  4. 输出提示给用户: "建议：模板可优化项 {N}，详见 .dev-flow/learnings.md §模板优化建议"
```

详细规则见 `references/learning-pipeline.md`。

#### 7.4 更新流程度量

将本次流程的执行数据追加到 `.dev-flow/metrics.md`：

```
| flow-id | 功能名称 | 开始日期 | 完成日期 | Phase1耗时 | ... | Review轮次 | E2E轮次 | 状态 |
| {id} | {name} | {start} | {end} | {minutes} | ... | {rounds} | {rounds} | completed |
```

更新"阶段统计"汇总（累计平均值）。

#### 7.5 输出学习摘要

```
本次 Dev-Flow 学习汇总:
- 新增 Phase 经验: {N} 条
- Review 问题模式: {N} 条 (累计 {M} 次)
- E2E 失败模式: {N} 条 (累计 {M} 次)
- 模板优化建议: {N} 项（待用户提 PR，详见 .dev-flow/learnings.md §模板优化建议）
- 跨流程知识沉淀: {N} 条 → .dev-flow/learnings.md
```

## Gate Conditions

- All changes committed (no uncommitted staged files)
- Commit messages follow conventional commits format
- Each commit includes Co-Authored-By and Flow-ID
- Commits are logically split (not one giant commit)
- No sensitive files committed
- User has been presented with push command but not auto-pushed
- Flow-state updated with all commit SHAs
- 学习汇总已写入 .dev-flow/learnings.md
- 度量数据已写入 .dev-flow/metrics.md

