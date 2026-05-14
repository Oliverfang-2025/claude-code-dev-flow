# Phase Common Helpers

> 共享步骤片段。被 phase 文件以 `Read phases/_common.md §<section>` 方式引用，
> 替代 12 个 phase 中重复的 boilerplate（之前每个 phase 都复制 Load Learning / Capture Learning / Update Flow State）。

## §load-learning

每个 phase 启动时执行：

1. `Grep .dev-flow/learnings.md` 匹配 `[phase:NN]` 标签的条目（仅当前 phase 相关）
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
- next_action: {重试 / Stop-and-replan / 输出问题等待用户回复}
```

## §gate-verification

每个 phase 完成前的 Gate 校验。自包含（v2.0 起不依赖外部 superpowers skill）：

### 验证原则

1. **不看报告，看实际**：不信任"已完成"的声明，验证实际状态
2. **端到端验证**：不只是单元级别，验证完整用户路径
3. **边界条件**：测试边界和异常，不只是 happy path
4. **不跳过**：发现问题时必须修复，不推迟

### 执行方式

传入本 phase 的 Gate 清单（在 phase 文件 ## Gates 段定义），逐项验证：

- 按 Gate 清单逐项执行验证命令
- 跑验证命令 → 检查输出 → 不通过则阻止标记 completed
- 每个 Gate 条件必须有明确的通过/不通过判定

### 通用验证清单

- [ ] 产出物存在且非空
- [ ] 核心功能路径可执行
- [ ] 错误处理正确
- [ ] 无遗留 TODO / placeholder
- [ ] 与设计文档一致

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

### 系统化调试（自包含，v2.0）

遇到错误时遵循系统化调试流程：

1. **观察**：收集完整的错误信息（堆栈、日志、状态）
2. **假设**：基于证据列出可能的根因（不猜测）
3. **验证**：设计最小实验验证每个假设
4. **修复**：确认根因后修复，不盲目尝试
5. **预防**：记录到 learnings 防止再次发生

### 统一错误处理

```markdown
## Error Handling

| 失败类型 | 行为 |
|---------|------|
| 编译/运行时错误 | 系统化调试：观察→假设→验证→修复→记录 |
| 阻塞 ≥3 轮 | 输出问题暂停等待用户回复 |
| 不可恢复 | 向用户提问（见下方平台适配） |
```

具体失败模式由 phase 文件追加。

## §platform-adaptation

各 phase 文件中的专有工具调用，按平台降级：

| Phase 文件中写 | Claude Code | Codex | Gemini CLI | Copilot/Cursor |
|---------------|-------------|-------|-----------|----------------|
| `Skill("name")` | `Skill` 工具 | Read 文件执行 | `activate_skill` | Read 文件执行 |
| `Agent(type, prompt)` | `Agent()` | `spawn_agent()` | 子 agent | 串行执行 |
| `AskUserQuestion` | `AskUserQuestion` | 直接输出等待回复 | 直接输出等待回复 | 直接输出等待回复 |
| `EnterWorktree` | `EnterWorktree` | `git worktree add` | `git worktree add` | `git worktree add` |
| `ExitWorktree` | `ExitWorktree` | `cd` + `git worktree remove` | `cd` + remove | `cd` + remove |
| `TodoWrite` | `TodoWrite` | `update_plan` | markdown checklist | markdown checklist |

**降级原则**：功能不丢，速度可能变慢。

