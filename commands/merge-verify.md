---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow Merge & Verify
description: "worktree合并回主工作区 + 2轮review + 2轮E2E"
phase: "09-merge-verify"
version: "1.0.0"
---

# /dev-flow:merge-verify — 合并验证

**执行方式**: 读取并执行 `.claude/skills/dev-flow/phases/09-merge-verify.md` 中的全部步骤。

**前置**: Phase 08 (e2e) 已完成
**产出**: 合并后验证通过的代码
**调用**: finishing-a-development-branch + review + e2e（2 轮）
**下一步**: `/dev-flow:commit`

**完整规范**: `.claude/skills/dev-flow/SKILL.md`
