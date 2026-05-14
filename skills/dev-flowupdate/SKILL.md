---
name: dev-flow:update
description: "检查并安装dev-flow更新。Triggers: '/dev-flow:update', '更新 dev-flow', 'update dev-flow'. Merge: dev-flow phase 11."
version: "2.0.0"
---

# Update: 更新检查

> dev-flow phase 11
> 独立可用，无前置阶段要求。

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## 执行步骤

Read `phases/11-update.md`，按指令执行：

1. **Check Current Version** — 读取当前 SKILL.md version 字段
2. **Check Remote Version** — 从 gitee 仓库获取最新版本
3. **Compare** — 如有更新 → 提示用户安装
4. **Install** — 按用户确认执行更新
5. **Verify** — 确认版本已更新

### 安装命令

```bash
# npm
npm install claude-code-dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git

# Claude Code
claude plugin add dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git

# Codex
codex plugin add dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git
```

### 数据保护

更新时保留项目本地数据：
- `state/learnings.md`（>200 字节时保留）
- `state/metrics.md`（>200 字节时保留）
- `state/flow-state.md`（模板，总是覆盖）

### 完成动作

Read `phases/_common.md §update-flow-state`

输出更新结果 + 当前版本号。
