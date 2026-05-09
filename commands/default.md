---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow
description: "查看 dev-flow 进度或开始新流程（推荐用 /dev-flow:quick / :standard / :full 入口）"
version: "1.0.0"
---

# /dev-flow — 无参数调用

执行 dev-flow skill 的「无参调用行为」：

1. 读取 `.claude/skills/dev-flow/SKILL.md` 获取完整阶段速查表 + 三档预设路由
2. 扫描 `PLAN/*-flow-state.md` 查找活跃流程
3. **有活跃流程** → 输出当前进度概览（按 flow-state 已完成阶段渲染 ✓/○）
4. **无活跃流程** → 用 `AskUserQuestion` 询问任务复杂度，引导用户选择预设：

```
本次任务复杂度？
A) quick    — S 级（1-3 文件 / 已知模式 / Bug fix）
B) standard — M 级（4-15 文件 / 1-2 模块 / 新 CRUD）
C) full     — L 级（16+ 文件 / 3+ 模块 / 跨模块改造）
D) 单 phase  — 只想触发某个阶段（如 /dev-flow:code-review）
```

5. 用户选 A/B/C → 提示对应入口命令；选 D → 列出所有 phase 命令

**参考**: `.claude/skills/dev-flow/SKILL.md` 中的「三档预设路由」「无参调用行为」「阶段速查」章节。
