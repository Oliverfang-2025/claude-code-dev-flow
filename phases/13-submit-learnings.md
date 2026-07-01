# Phase 13 — Submit Learnings（在本仓库提 learning 分支）

> Trigger: Phase 11 完成后自动提示，或手动执行 `/dev-flow:submit-learnings`
> 这是一个独立命令，不在 11 步主流程中。

## Objective

将本次 dev-flow 积累的学习数据 / 度量数据 / 模板优化以独立的 `learning/*` 分支
提交到当前**项目仓库**（即 `{{project_root}}`），由用户决定何时合并。

> 决策 6（PLAN 20260508_05）：唯一沉淀点是 `.dev-flow/learnings.md`，
> 不再向独立 dev-flow 仓库或 `.project-knowledge/` 同步。

## Pre-conditions

- Phase 11 (commit) completed
- 当前在主仓库 `{{project_root}}`
- `.claude/skills/dev-flow/` 已纳入版本控制（`.gitignore` 例外规则已配置）

## Required Reading

1. `{{config.project_rules.feedback_lifecycle}}` — Feedback → Rules 升级路径与归档流程；如未配置则 Read `{skill_base}/references/governance/feedback-lifecycle.md`

## Step-by-Step Instructions

### Step 0: Sensitive Scan + Archive Safety

提交学习分支前先复扫学习库，确保旧数据也不会泄露敏感信息：

```bash
python scripts/dev_flow_state.py sanitize-learnings --learnings-file .dev-flow/learnings.md
```

规则：
- 输出 `Sensitive values redacted: N` 且 `N > 0` 时，后续 diff/commit 摘要必须说明已脱敏。
- 新增学习条目只能通过 `capture-learning` 写入；不要手工追加 `.dev-flow/learnings.md`。
- 若 `.dev-flow/learnings.md` 已触发归档，learning 分支必须同时包含 `learnings.archive-{YYYYMM}.md` 与主文件中的 `## 归档索引`。

### Step 1: Detect Changes

只看本仓库内的 dev-flow state / prompts / phases 是否有变更：

```bash
git status --short -- \
  .dev-flow/learnings.md \
  .dev-flow/metrics.md \
  .claude/skills/dev-flow/prompts/ \
  .claude/skills/dev-flow/phases/
```

### Step 2: Prompt User

如果检测到变更：

```
本次 Dev-Flow 积累了以下变更:
- .dev-flow/learnings.md: +{N} 条新经验
- .dev-flow/metrics.md: +1 次执行记录
- prompts/{file}: 模板已优化（如有）

是否切到 learning 分支提交? (Y/n)
```

如果没有变更：
```
本次无新增学习数据需要提交。
```
→ 结束。

### Step 3: Create Learning Branch（在主仓库内）

```bash
# 当前应已在主仓库根目录
git checkout -b learning/{YYYYMMDD}-{flow-id}
```

> 不切换工作目录、不再 clone 第三方 dev-flow 仓库。

### Step 4: Stage Changes

```bash
git add \
  .dev-flow/learnings.md \
  .dev-flow/metrics.md

# 如果模板或 phase 文件被自优化修改：
git add .claude/skills/dev-flow/prompts/ .claude/skills/dev-flow/phases/
```

### Step 5: Commit Changes

```bash
git commit -m "$(cat <<'EOF'
learning({flow-id}): {N} 条新经验 + {N} 次度量记录

新增 Phase 执行经验:
- {summary of key learnings}

Review 问题模式更新:
- {summary if any}

E2E 失败模式更新:
- {summary if any}

模板优化: {yes/no, list if yes}

Flow-ID: {flow-id}
Co-Authored-By: {{config.commit.co_author}}
EOF
)"
```

### Step 6: Push（需用户确认）

按 CLAUDE.md §提交前强制门禁，push 前必须用户确认（向用户提问：Claude Code: AskUserQuestion；其他: 直接输出等待回复）：

```bash
# 草稿
git push -u origin learning/{YYYYMMDD}-{flow-id}
```

用户确认后再执行。

### Step 7: PR 提示（不自动创建）

由于本项目托管在 Gitee 且无 CLI，输出 PR 链接草稿，用户在浏览器手动创建：

```
分支已推送：learning/{YYYYMMDD}-{flow-id}

请在 Gitee 创建 PR：
  目标分支：main（或 oliver-Dev）
  标题：learning({flow-id}): {N} 条新经验
  说明：复制本次 commit message 即可
```

如果未来配置了 `gh` 或 Gitee CLI，可在此处替换为自动创建命令。

## Error Handling

| Condition | Action |
|-----------|--------|
| 当前不在主仓库 | 提示用户 `cd` 回主仓库后重试 |
| `.claude/` 被 .gitignore 完全屏蔽 | 检查例外规则：`!/.claude/skills/dev-flow/`、`!/.claude/rules/` |
| Push 失败（权限） | 提示检查 SSH key / token |
| 分支已存在 | 追加 `-v2`, `-v3` 后缀 |
| 用户拒绝 push | 保留本地分支，提示稍后手动 `git push` |
| stale `in_progress` | 生成 `RESUME.md`，重新执行 `sanitize-learnings` 和 learning diff 后继续 |

## PR Review 建议

给 review 者（团队 lead）的 checklist：
- [ ] 学习经验是否有价值（非显而易见的发现）
- [ ] 模板优化是否合理（不影响已有 phase 编排结构）
- [ ] 无敏感信息泄露（不包含具体业务数据）
- [ ] 增量去重正确（无重复条目）


