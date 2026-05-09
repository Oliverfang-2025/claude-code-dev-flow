---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow Standard
description: "M 级标准通道（4-15 文件 / 1-2 模块）：design → plan → implement → code-review → e2e → verify → merge-verify → commit"
version: "1.0.0"
---

# /dev-flow:standard — M 级标准通道

适用场景：4-15 文件改动、1-2 模块、有集成点（如新 CRUD 模块、Service 层重构）。

## 跑哪些阶段

```
01-design → 04-plan → 05-worktree → 06-implement → 07-code-review
  → 08-e2e → 08b-verify → 09-merge-verify (简化版) → 10-commit
```

跳过：02-review（设计评审，仅 full 触发）/ 03-test-doc（按需）/ 12-submit-learnings。

## 强制门控

- design 阶段触发 Phase 0 引用清单核实（`.claude/rules/design-plan-anti-hallucination.md` Phase 0-A/B/C/D）
- plan 阶段触发 schema-preflight（涉及 DB 变更时）
- code-review 走 4 视角（js-cim-verifier × 4 prompt）
- 9-merge-verify 简化为 1 轮 review + 1 轮 E2E（与 07/08 共享 3 轮上限）
- 10-commit 强制 AskUserQuestion 等用户确认

## 执行流程

1. 加载 dev-flow SKILL.md 「三档预设路由」章节
2. 创建 flow-state（标注 preset=standard）
3. 按上述阶段顺序执行，每阶段完成更新 flow-state
4. 任意阶段失败 → Stop-and-replan，不硬推
