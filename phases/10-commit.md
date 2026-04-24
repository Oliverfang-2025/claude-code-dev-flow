# Phase 10 — Git Commit

> Trigger: `/dev-flow:commit` or automatic after merge verification completes.

## Objective

Create atomic git commits following the project commit strategy. Split changes into logical commits, include co-author attribution, and present a summary for user review before pushing.

## Pre-conditions

- Phase 9 (merge-verify) completed — code merged and verified in main workspace
- All E2E tests pass
- No uncommitted compile errors or test failures
- Working directory is the main workspace (not worktree)

## Step-by-Step Instructions

### Step 1: Check Git Status

List all changed files to understand the full scope:

```bash
git status
git diff --name-status HEAD
```

Categorize files by type:
- `.gitignore` changes
- DDL scripts (`sql/upgrade/`)
- Backend Java files (domain, mapper, service, controller)
- Frontend Vue/JS files (views, API, routes)
- Existing file modifications (integration changes)
- E2E test files
- Documentation files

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

DDL scripts + Domain + Mapper + Service + Controller:

```bash
git add \
  ktg-mes/sql/upgrade/{YYYYMMDD}/*.sql \
  ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/domain/*.java \
  ktg-mes/ktg-mes/src/main/resources/mapper/{module}/*.xml \
  ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/mapper/*.java \
  ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/service/*.java \
  ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/service/impl/*.java \
  ktg-mes/ktg-mes/src/main/java/com/ktg/mes/{module}/controller/*.java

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
  ktg-mes-ui/src/api/{module}/*.js \
  ktg-mes-ui/src/views/{module}/**/*.vue \
  ktg-mes-ui/src/router/*.js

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
git add ktg-mes-ui/tests/e2e/*.spec.js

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

### Step 4: Do NOT Auto-Push

After all commits are created, **wait for user confirmation** before pushing.

Present the commit summary and push command, but do not execute it.

### Step 5: Update Flow State

Update the flow-state file:
- Phase 10 status: `completed`
- Record all commit SHAs
- Record branch name for push

```
### Phase 10: Commit
- commits created: {N}
- SHAs:
  - {sha1}: chore: .gitignore cleanup
  - {sha2}: feat({module}): new feature core
  - {sha3}: feat({module}): frontend pages
  - {sha4}: feat({module}): integration
  - {sha5}: test(e2e): full test suite
- branch: feature/{branch-name} or dev01
```

### Step 6: Output Summary

Present the final dev-flow completion summary:

```
============================================================
  Dev-Flow 完成!
============================================================

  设计文档:  PLAN/{YYYYMMDD}_NN_xxx-design.md
  测试文档:  PLAN/{YYYYMMDD}_NN_xxx-test-plan.md
  实施计划:  PLAN/{YYYYMMDD}_NN_xxx-plan.md

  Commits:   {sha1}..{shaN} ({N} commits)

  待推送分支: {branch-name} → origin/dev01

  确认推送? 请执行:
    git push origin {branch-name}:dev01

============================================================
```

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

扫描 flow-state 中每个 Phase 的 learning 区块，提取：
- 编译失败及解决方式
- Review 发现的问题模式
- E2E 失败的根因分类
- 业务逻辑 bug
- 设计文档缺失项

#### 7.2 合并到 state/learnings.md

**增量去重规则**（严格执行）：

1. **语义比对**：逐条将新经验与已有条目比对
2. **相同语义 = 跳过**：已有条目表达了相同意思 → 不写入
3. **部分重叠 = 合并**：将新信息合并到已有条目
4. **全新内容 = 追加**：与所有已有条目都不重叠 → 追加
5. **冲突内容 = 以新替旧**：新内容与已有矛盾 → 替换旧条目

按 Phase 分区写入 `state/learnings.md`：

```
### Design Phase (01)
| 日期 | 经验描述 | 触发场景 | 预防措施 |
| {date} | {learning} | {trigger} | {prevention} |
```

#### 7.3 模板自优化检查

检查 learnings.md 中的"Review 常见问题模式"和"E2E 常见失败模式"：

```
如果某一类问题累计出现 ≥ 3 次:
  1. 将该问题固化为 design-template.md 的预检项
  2. 将该问题写入对应 review-*.md prompt 的 Review 重点
  3. 如果是 E2E 失败模式，写入 test-doc-template.md 的必测项
  4. 记录到 learnings.md 的"模板优化记录"表
  5. 输出提示: "模板已自动优化: {template} 新增预检项: {item}"
```

#### 7.4 同步业务/编码知识到 .project-knowledge/

从学习记录中筛选业务/编码相关的知识点，同步到项目知识库：

```
如果发现新的业务逻辑 bug 或编码模式:
  1. 读取 .project-knowledge/ 下的对应文件
  2. 执行同样的增量去重规则
  3. 写入 .project-knowledge/project-pitfalls.md 或 coding-patterns.md
  4. 记录到 learnings.md 的"知识同步记录"表
  5. 输出提示: "已同步知识到 {file}: {summary}"
```

#### 7.5 更新流程度量

将本次流程的执行数据追加到 `state/metrics.md`：

```
| flow-id | 功能名称 | 开始日期 | 完成日期 | Phase1耗时 | ... | Review轮次 | E2E轮次 | 状态 |
| {id} | {name} | {start} | {end} | {minutes} | ... | {rounds} | {rounds} | completed |
```

更新"阶段统计"汇总（累计平均值）。

#### 7.6 输出学习摘要

```
本次 Dev-Flow 学习汇总:
- 新增 Phase 经验: {N} 条
- Review 问题模式: {N} 条 (累计 {M} 次)
- E2E 失败模式: {N} 条 (累计 {M} 次)
- 模板优化: {N} 项
- 知识同步: {N} 条 → .project-knowledge/
```

## Gate Conditions

- All changes committed (no uncommitted staged files)
- Commit messages follow conventional commits format
- Each commit includes Co-Authored-By and Flow-ID
- Commits are logically split (not one giant commit)
- No sensitive files committed
- User has been presented with push command but not auto-pushed
- Flow-state updated with all commit SHAs
- 学习汇总已写入 state/learnings.md
- 度量数据已写入 state/metrics.md
