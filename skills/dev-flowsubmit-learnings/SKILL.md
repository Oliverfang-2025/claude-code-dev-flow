---
name: dev-flow:submit-learnings
description: "经验数据去重、合并到 learnings 文件并提交（可选阶段）"
version: "2.0.2"
---

# Submit-Learnings: 学习数据提交

> 合并自 dev-flow phase 12 + superpowers:writing-skills (精简版)

## 前置检查

- Phase 10 (commit) 已完成（建议）
- 无前置也可手动触发

## 项目配置

Read `.dev-flow/config.md`，缓存 config。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

## Part I: 经验提取原则（精炼自 superpowers:writing-skills）

### 提取触发条件

不是每次都提取。仅在以下情况出现时才记录：

1. **编译/运行时错误根因** — 耗时 ≥10 分钟才定位的
2. **计划与实际偏差** — plan 声称 X，实际是 Y
3. **新发现的业务规则或代码模式** — 之前不知道的
4. **subagent 兜底协议触发** — lint 通过但运行时 undefined

### 提取格式

追加到 flow-state 的 Learnings 表：

```
| {phase-NN} | {YYYY-MM-DD} | {一句话经验} | {触发场景} | {预防措施} |
```

### 去重规则

写入 `.dev-flow/learnings.md` 前必须执行语义比对：

| 情况 | 处理 |
|------|------|
| 相同语义 | 跳过（不重复添加） |
| 部分重叠 | 合并（保留新条目的额外细节） |
| 全新内容 | 追加 |
| 冲突内容 | 以新替旧（保留旧条目摘要在历史区） |

### 不硬凑

"没什么特别的" → 不记录。垃圾数据稀释好数据。

没有满足触发条件的经验 → 跳过提交，输出 "本次无新经验需要提交。"

## Part II: Dev-Flow 学习提交执行

### 执行步骤

Read `{skill_base}/phases/12-submit-learnings.md`，按指令执行：

1. **Check for New Learnings** — 读取 flow-state 中的 Learnings 表
2. **Deduplicate** — 按 Part I 的去重规则与 `.dev-flow/learnings.md` 比对
3. **Merge** — 增量合并新经验到 `.dev-flow/learnings.md`
4. **Create Branch** — `learning/{YYYYMMDD}-{flow-id}`
5. **Commit** — 提交 learnings + metrics 变更
6. **Push + PR** — 确定目标仓库：从 `{skill_base}/.git/config` 获取 upstream remote URL（即 dev-flow 插件仓库地址）。push 到该仓库，输出 PR 创建命令（不自动创建 PR）。无 remote 配置时提示用户手动指定

### 完成动作

Read `{skill_base}/phases/_common.md §update-flow-state` — 标记 Phase 12 = completed（如有活跃 flow-state）

输出：
- 新增了多少条经验
- 跳过了多少条重复
- PR 分支名和创建命令

