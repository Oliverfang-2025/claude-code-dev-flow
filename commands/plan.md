---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow Plan
description: "防幻觉核实 + 产出任务级实施计划（2-5分钟粒度）"
phase: "04-plan"
version: "1.0.0"
---

# /dev-flow:plan — 实施计划

**执行方式**: 读取并执行 `.claude/skills/dev-flow/phases/04-plan.md` 中的全部步骤。

**前置**: Phase 03 (test-doc) 已完成
**产出**: `PLAN/...-plan.md`（DDL→Domain→Mapper→Service→Ctrl→Vue 顺序）
**调用**: writing-plans skill + plan-template.md
**下一步**: `/dev-flow:worktree`

**完整规范**: `.claude/skills/dev-flow/SKILL.md`
