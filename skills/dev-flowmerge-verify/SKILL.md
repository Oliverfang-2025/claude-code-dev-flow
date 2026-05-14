---
name: dev-flow:merge-verify
description: "worktree合并回主工作区 + 1轮review + 1轮E2E。Triggers: '/dev-flow:merge-verify', '合并验证', 'merge'. Merge: superpowers:finishing-a-development-branch v5.1.0 + dev-flow phase 09."
version: "2.0.0"
---

# Merge-Verify: 合并验证

> 合并自 superpowers:finishing-a-development-branch v5.1.0 + dev-flow phase 09

## 前置检查

- 验证 flow-state 中 Phase 08b (verify) = completed
- Phase 07 (code-review) 和 Phase 08 (e2e) 在 worktree 内已通过
- 前置不满足 → 提示先做缺失阶段

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## Part I: Finishing a Development Branch（来自 superpowers）

### 合并决策

完成开发后，决定如何集成工作：

1. **确认所有测试通过** — 包括 E2E 和业务验证
2. **选择合并策略** — merge / rebase / squash
3. **执行合并** — 回到主分支，合并功能分支
4. **冲突处理** — 暂停等待手动解决
5. **合并后验证** — 在主工作区重新编译和测试

## Part II: Dev-Flow 合并验证（dev-flow 增量）

### 执行步骤

Read `phases/09-merge-verify.md`，按指令执行：

1. **Merge** — worktree 分支合并到目标分支 + 编译验证
2. **List Changed Files** — 展示合并变更
3. **Post-Merge Code Review** — 4 专家并行 review（1 轮，最多 3 次修复）
4. **Post-Merge E2E** — 全量重跑 P0+P1
5. **Update Flow State** — Phase 09 → completed
6. **Capture Learning** — 记录合并经验

### 平台适配

| 平台 | Worktree 操作 | Agent 调用 | 用户提问 |
|------|-------------|-----------|----------|
| Claude Code | `ExitWorktree` | `Agent()` | `AskUserQuestion` |
| Codex | `cd` + `git worktree remove` | `spawn_agent()` | 直接输出等待回复 |
| 其他 | git 命令 | 串行 | 直接输出等待回复 |

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:commit`
