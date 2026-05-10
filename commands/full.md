---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow Full
description: "L 级完整通道（16+ 文件 / 3+ 模块）：完整 11 阶段 + 设计评审 + 完整 E2E"
version: "1.0.0"
---

# /dev-flow:full — L 级完整通道

适用场景：16+ 文件改动、3+ 模块、跨模块依赖（如 CM 模块 55+ 文件、4 模块桥接）。

## 跑哪些阶段

```
01-design → 02-review → 03-test-doc → 04-plan → 05-worktree
  → 06-implement → 07-code-review → 08-e2e → 08b-verify
  → 09-merge-verify → 10-commit
```

可选追加：12-submit-learnings（积累跨流程经验时）

## 强制门控

- design 阶段：完整 Phase 0 防幻觉协议（A/B/C/D 全跑）+ design-compliance-ux-gate
- 02-review：4 视角并行评审设计文档（架构/后端/前端/DB），Critical 必须修复
- test-doc：基于设计文档生成 N/E/B/CHAIN 用例 + 幂等测试数据 SQL
- plan：完整 Phase 0 引用清单 + schema-preflight Snapshot
- code-review：4 视角并行 + Critical/Important/Minor/Praise 4 档
- e2e：跨模块全链路 + 真实角色矩阵（参考 e2e-real-data-validation.md）
- 9-merge-verify：1 轮 review + 1 轮 E2E（与 07/08 共享 3 轮上限）
- commit：强制 AskUserQuestion 等用户确认 + 原子拆分

## 执行流程

1. 加载 dev-flow SKILL.md 「三档预设路由」章节
2. 创建 flow-state（标注 preset=full）
3. 按完整 11 阶段顺序执行
4. 每阶段 Gate Conditions 不通过 → Stop-and-replan，不进下一阶段

## 何时考虑降级

如果实际改动收敛到 < 16 文件且模块数 < 3，可以从中段切到 standard：
- design/review 已完成 → 直接进入 04-plan 即可（不重做 design）
- 跳过 02-review 不再补回（已做就是已做）
