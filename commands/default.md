---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow
description: "查看 dev-flow 进度或开始新流程"
version: "1.0.0"
---

# /dev-flow — 无参数调用

执行 dev-flow skill 的「无参调用行为」：

1. 读取 `.claude/skills/dev-flow/SKILL.md` 获取完整阶段速查表
2. 扫描 `PLAN/*-flow-state.md` 查找活跃流程
3. 输出当前进度概览（有活跃流程时）或可用操作提示（无活跃流程时）
4. 用 AskUserQuestion 询问用户想要做什么

**参考**: `.claude/skills/dev-flow/SKILL.md` 中的「无参调用行为」和「阶段速查」章节。
