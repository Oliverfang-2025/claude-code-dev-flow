---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow Quick
description: "S 级快速通道（1-3 文件 / 已知模式）：implement → code-review → commit"
version: "1.0.0"
---

# /dev-flow:quick — S 级快速通道

适用场景：1-3 文件改动、单模块、已知模式（如 Bug fix、加字段、调验证）。

## 跑哪些阶段

```
06-implement → 07-code-review → 10-commit
```

跳过：design / review / test-doc / plan / worktree / e2e / verify / merge-verify。

## 强制门控

按 CLAUDE.md §提交前强制门禁，commit 前必须：
1. Lint 通过（`mvn clean install -DskipTests` 或 `npm run lint`）
2. 自查 diff 关键点
3. 功能验证（截图/接口）
4. **AskUserQuestion 等用户确认才 commit**

## 执行流程

1. 加载 dev-flow SKILL.md 「三档预设路由」章节
2. 创建 flow-state（标注 preset=quick）
3. 直接进入 06-implement
4. 完成 06 → 自动 07-code-review（仅触发 1 个最相关视角，非 4 视角全跑）
5. 07 通过 → 进入 10-commit（强制 AskUserQuestion）

## 何时升级到 standard

发现实际改动超 3 文件 / 涉及多模块 / 需要新建表 → 立即停下，提示用户：

> "本次改动已超 quick 范围（{N} 文件 / {M} 模块），建议切到 /dev-flow:standard 重新规划。"
