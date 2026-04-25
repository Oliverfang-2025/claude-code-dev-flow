---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow Review
description: "4专家（架构/后端/前端/DB）并行评审设计文档"
phase: "02-review"
version: "1.0.0"
---

# /dev-flow:review — 设计评审

**执行方式**: 读取并执行 `.claude/skills/dev-flow/phases/02-review.md` 中的全部步骤。

**前置**: Phase 01 (design) 已完成
**产出**: 评审报告，Critical 自动修复
**调用**: 4 个专家 Agent 并行 + review-*.md 模板
**下一步**: `/dev-flow:test-doc`

**完整规范**: `.claude/skills/dev-flow/SKILL.md`
