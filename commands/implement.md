---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow Implement
description: "按计划执行代码修改，每模块编译验证"
phase: "06-implement"
version: "1.0.0"
---

# /dev-flow:implement — 代码实现

**执行方式**: 读取并执行 `.claude/skills/dev-flow/phases/06-implement.md` 中的全部步骤。

**前置**: Phase 05 (worktree) 已完成
**产出**: 代码变更（后端+前端+DDL），编译通过
**调用**: executing-plans skill
**下一步**: 自动触发 `/dev-flow:code-review`

**完整规范**: `.claude/skills/dev-flow/SKILL.md`
