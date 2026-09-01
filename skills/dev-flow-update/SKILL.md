---
name: dev-flow:update
description: "检查并安装dev-flow更新。Triggers: '/dev-flow:update', '更新 dev-flow', 'update dev-flow'. Merge: dev-flow phase 12."
version: "3.0.0"
phase_index_ref: "phases/_index.yaml#12"
---

# Update: dev-flow 版本更新

> 合并自 dev-flow phase 12

## 前置检查

无前置阶段要求。可随时独立触发。

## 项目配置

Read `.dev-flow/config.md`，缓存 config。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

### skill_base 推断（无 flow-state 时）

update 可独立触发（无活跃 flow-state）。此时 `skill_base` 按以下优先级推断：

1. `flow-state` 中存在 `skill_base` 字段 → 直接使用
2. 按平台默认路径推断：
   - Claude Code → `.claude/skills/dev-flow/`
   - Codex → `.codex/skills/dev-flow/`
   - Gemini CLI → `gemini-extension.json` 中注册的路径
   - Copilot / Cursor → 插件注册路径
3. 以上均不可用 → 提示用户手动指定 `skill_base`


## 版本检查

### 检查流程

1. **读取当前版本** — Read `package.json` 的 `version` 字段
2. **获取远程版本** — `git fetch --tags` 获取最新标签
3. **对比版本** — 当前版本 vs 最新标签
4. **展示变更** — 如果有更新，显示 CHANGELOG 中最近 3 个版本的变更摘要
5. **询问用户** — 是否更新？

### CHANGELOG 展示规则

展示最近 3 个版本的变更摘要，格式：

```
v2.1.0 (2026-05-20)
  + 新增 team-learnings 集成
  * 优化 implement skill 的 subagent 调度

v2.0.1 (2026-05-17)
  * 修复 Windows PowerShell 安装路径问题

v2.0.0 (2026-05-14)
  + 多平台插件化重构
  + 13 个子 skill 拆分
```

### 本地数据保留

更新时 `git pull` 不会覆盖以下项目本地文件：
- `.dev-flow/learnings.md` — 项目经验数据
- `.dev-flow/metrics.md` — 执行度量数据
- `.dev-flow/config.md` — 项目配置

这些文件位于项目根 `.dev-flow/` 目录，不在插件仓库内。

## 执行步骤

Read `{skill_base}/phases/12-update.md`，按指令执行：

1. **Check Version** — 读取当前版本，拉取远程标签
2. **Compare** — 判断是否有更新
3. **Show Changelog** — 展示变更摘要
4. **Update** — 用户确认后 `git pull`
5. **Verify** — 运行 `{skill_base}/scripts/doctor.ps1`（Windows）或 `{skill_base}/scripts/doctor.sh`（Unix）确认更新成功

### 回滚

如果更新后发现问题：

```bash
cd {skill_base}  # 从 flow-state 获取 skill 安装路径
# Claude Code: .claude/skills/dev-flow
# Codex: .codex/skills/dev-flow
# Gemini CLI: gemini-extension.json 注册路径
# Copilot/Cursor: 插件注册路径
git checkout <previous-sha>
```

记录回滚 SHA（更新前先记录 `git rev-parse HEAD`）。

### 完成动作

输出更新结果 + 当前版本号。
