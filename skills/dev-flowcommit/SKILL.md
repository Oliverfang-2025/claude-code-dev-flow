---
name: dev-flow:commit
description: "原子提交拆分（不自动push）。Triggers: '/dev-flow:commit', '提交', 'commit'. Merge: dev-flow phase 10."
version: "2.0.0"
---

# Commit: 原子提交

> dev-flow phase 10

## 前置检查

- 验证 flow-state 中 Phase 09 (merge-verify) = completed（standard/full 预设）
- quick 预设：Phase 07 (code-review) = completed + 用户确认跳过 E2E/merge-verify
- standard/full：所有 E2E 测试通过
- 工作目录是主工作区（非 worktree）
- 前置不满足 → 提示先做 merge-verify

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## 执行步骤

Read `phases/10-commit.md`，按指令执行：

1. **Check Git Status** — 列出所有变更文件，按类型分类
2. **提交前强制门禁** — 4 步确认（Lint/审查/功能验证/用户确认）
3. **Atomic Commit Splitting** — 按顺序拆分：
   - Commit 1: `.gitignore` cleanup（如需）
   - Commit 2: `feat({module}): 核心功能` — DDL + Domain + Mapper + Service + Controller
   - Commit 3: `feat({module}): 前端页面` — Vue + API + Router
   - Commit 4: `feat({module}): 集成联动` — 修改的现有文件
   - Commit 5: `test(e2e): 全量测试`
   - Commit 6: `docs: 设计文档`（可选）
4. **Auto-Learning Consolidation** — 学习汇总
   - 读取 flow-state 学习记录
   - 语义去重合并到 `.dev-flow/learnings.md`
   - 模板优化建议（只输出不修改）
   - 更新流程度量 `.dev-flow/metrics.md`
5. **Output Summary** — 完成摘要
6. **等用户确认 push**（不自动执行）

### 每个 Commit 必须包含

- 描述性 message（conventional commits 格式）
- Flow-ID reference
- Co-Authored-By: `{{config.commit.co_author}}`
- HEREDOC 格式

### 平台适配

| 平台 | 用户确认 |
|------|---------|
| Claude Code | `AskUserQuestion` |
| Codex | 直接输出等待用户回复 |
| 其他 | 直接输出等待用户回复 |

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成摘要 + push 命令草稿（等用户确认）

