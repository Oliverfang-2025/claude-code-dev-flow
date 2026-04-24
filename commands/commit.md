---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow Commit
description: "原子提交拆分（gitignore→DDL→核心→前端→集成→E2E），不自动push"
phase: "10-commit"
version: "1.0.0"
---

# /dev-flow:commit — Git 提交

**执行方式**: 读取并执行 `.claude/skills/dev-flow/phases/10-commit.md` 中的全部步骤。

**前置**: Phase 09 (merge-verify) 已完成
**产出**: 多个原子 commit（不自动 push）
**调用**: CLAUDE.md 提交策略
**注意**: 提交后自动执行学习汇总

**完整规范**: `.claude/skills/dev-flow/SKILL.md`
