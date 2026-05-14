---
name: dev-flow:submit-learnings
description: "将本次学习数据提交到仓库（PR）。Triggers: '/dev-flow:submit-learnings', '提交学习数据', 'submit learnings'. Merge: superpowers:writing-skills v5.1.0（精简）+ dev-flow phase 12."
version: "2.0.0"
---

# Submit-Learnings: 学习数据提交

> 合并自 superpowers:writing-skills（精简）+ dev-flow phase 12
> Phase 10 完成后可选执行，独立命令。

## 前置检查

- Phase 10 (commit) 已完成
- 当前在主仓库
- `.claude/skills/dev-flow/` 已纳入版本控制

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## 执行步骤

Read `phases/12-submit-learnings.md`，按指令执行：

1. **Detect Changes** — 检查 learnings / metrics / prompts / phases 是否有变更
2. **Prompt User** — 展示变更摘要，确认是否提交
3. **Create Learning Branch** — `learning/{YYYYMMDD}-{flow-id}`
4. **Stage Changes** — git add 学习数据文件
5. **Commit Changes** — 带详细 commit message
6. **Push**（需用户确认）— `git push -u origin learning/{branch}`
7. **PR 提示** — 输出 Gitee PR 链接草稿

### 从 writing-skills 继承的能力

- skill 优化建议（从 learnings.md 中高频问题提炼）
- 不自动修改 skill 文件，只输出建议
- 由用户通过 PR 流程更新

### 平台适配

| 平台 | 用户确认 |
|------|---------|
| Claude Code | `AskUserQuestion` |
| Codex | 直接输出等待回复 |
| 其他 | 直接输出等待回复 |

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出推送结果 + PR 创建指引。
