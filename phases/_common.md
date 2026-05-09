# Phase Common Helpers

> 共享步骤片段。被 phase 文件以 `Read phases/_common.md §<section>` 方式引用，
> 替代 12 个 phase 中重复的 boilerplate（之前每个 phase 都复制 Load Learning / Capture Learning / Update Flow State）。

## §load-learning

每个 phase 启动时执行：

1. `Grep state/learnings.md` 匹配 `[phase:NN]` 标签的条目（仅当前 phase 相关）
2. 不要全量加载整个 learnings.md（节省 token）
3. 找到的条目作为额外上下文：
   - 已知踩坑 → 主动避免
   - 历史失败模式 → 纳入决策
   - 已固化的模板优化 → 沿用

如无匹配条目，跳过此步。

## §capture-learning

> 触发条件：本 phase 出现以下情况之一才记录（**不强制每次记录**）：
> - 编译/运行时错误根因（耗时 ≥10 分钟才定位）
> - 计划与实际偏差（plan 声称 X，实际是 Y）
> - 新发现的业务规则或代码模式
> - subagent 兜底协议触发（lint 通过但运行时 undefined）

记录格式（追加到 flow-state 的 Learnings 表）：

```
| {phase-NN} | {YYYY-MM-DD} | {一句话经验} | {触发场景} | {预防措施} |
```

不要为"没什么特别的"硬凑条目（垃圾数据稀释好数据）。

## §update-flow-state

每个 phase 完成时更新 flow-state：

```markdown
### Phase {NN}: {Name}
- status: completed
- completed_at: {ISO timestamp}
- outputs: {产出文件路径或字段列表}
- duration: {分钟数，可选}
- learnings_captured: {本 phase 写入 learnings.md 的条数}
```

如果 phase 失败：

```markdown
### Phase {NN}: {Name}
- status: failed
- failed_at: {timestamp}
- failure_reason: {根因}
- next_action: {重试 / Stop-and-replan / AskUserQuestion}
```

## §gate-verification

每个 phase 完成前的 Gate 校验，**统一委托给 `superpowers:verification-before-completion` skill**：

调用方式：传入本 phase 的 Gate 清单（在 phase 文件 ## Gates 段定义），让该 skill 执行：
1. 跑验证命令
2. 检查输出
3. 不通过 → 阻止标记 completed

不再每个 phase 自定义 Gate 检查逻辑（避免重复 + 享受 superpowers:verification-before-completion 的演进收益）。

如果 `superpowers:verification-before-completion` 不可用（用户没装该插件），降级为本地手工 Gate 检查（按 phase 文件 ## Gates 段清单）。

## §required-reading-pattern

每个 phase 文件的 `## Required Reading` 段统一格式：

```markdown
## Required Reading

执行本 phase 前必须 Read 项目级真源（如 `{{config.project_rules.*}}` 已配置）：

1. `{{config.project_rules.<rule_name>}}` — {为什么需要}
2. ...
```

如果 `config.project_rules.*` 字段缺失，phase 直接跳过该 Required Reading（不报错）。

## §error-handling-pattern

每个 phase 的 `## Error Handling` 段统一格式：

```markdown
## Error Handling

| 失败类型 | 行为 |
|---------|------|
| 编译/运行时错误 | 触发 `superpowers:systematic-debugging`（如可用） |
| 阻塞 ≥3 轮 | 提示用户用 `/codex:rescue`（如可用） |
| 不可恢复 | AskUserQuestion 暂停 |
```

具体失败模式由 phase 文件追加。
