---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow Test Doc
description: "从设计文档生成测试用例 + 幂等测试数据SQL"
phase: "03-test-doc"
version: "1.0.0"
---

# /dev-flow:test-doc — 测试文档

**执行方式**: 读取并执行 `.claude/skills/dev-flow/phases/03-test-doc.md` 中的全部步骤。

**前置**: Phase 02 (review) 已完成
**产出**: `PLAN/...-test-plan.md`（N/E/B/CHAIN 用例 + 幂等 SQL）
**调用**: test-doc-template.md
**下一步**: `/dev-flow:plan`

**完整规范**: `.claude/skills/dev-flow/SKILL.md`
