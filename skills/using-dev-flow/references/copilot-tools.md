# Copilot CLI / Cursor Tools Reference

> dev-flow Copilot CLI 和 Cursor 适配层的工具映射。
> 由 using-dev-flow SKILL.md 加载，在整个会话期间有效。

## 工具映射表

| Claude Code | Copilot CLI / Cursor | 说明 |
|-------------|---------------------|------|
| `Skill("name")` | 读取对应 skill 文件并遵循其指令 | 无原生 skill 工具 |
| `Agent(type, prompt)` | 不支持并行 agent → 串行执行 | 逐个处理 |
| `TodoWrite` | 无原生工具 → 用 markdown checklist 追踪 | 内联 |
| `AskUserQuestion` | 直接输出问题，等待用户回复 | 无专属工具 |
| `EnterWorktree` | `git worktree add -b {branch} {path} && cd {path}` | 直接 git 命令 |
| `ExitWorktree` | `cd` 回主目录 + `git worktree remove` | 同上 |
| `Read`, `Write`, `Edit` | 原生文件操作 | 等价 |
| `Bash` | 原生 shell 工具 | 等价 |
| `Glob`, `Grep` | 原生搜索工具 | 等价 |

## 限制

- **无并行 Agent**：4 专家并行审查 → 串行逐个执行
- **无原生 Skill 工具**：所有 skill 通过 Read 文件加载
- **无 TodoWrite**：使用 markdown checklist 或注释追踪进度

## Cursor Hooks

Cursor 通过 `hooks/hooks-cursor.json` 注册 pre-commit / post-commit 钩子。

## MCP 图谱工具降级

图谱工具不可用时，跳过图谱辅助步骤，用文件搜索替代调用链追踪。
