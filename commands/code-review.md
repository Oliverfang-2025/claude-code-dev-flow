---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow Code Review
description: "4专家并行审查git diff，Critical自动修复。可在任意阶段手动触发"
phase: "07-code-review"
version: "1.0.0"
---

# /dev-flow:code-review — 代码评审

**执行方式**: 读取并执行 `.claude/skills/dev-flow/phases/07-code-review.md` 中的全部步骤。

**前置**: 无强制前置（可在任意阶段手动触发）
**可选参数**: `--scope=design|code|full`（默认 full）
**产出**: 评审报告 + 自动修复
**调用**: requesting-code-review skill + 4 个专家 Agent 并行
**下一步**: `/dev-flow:e2e`

**完整规范**: `.claude/skills/dev-flow/SKILL.md`
