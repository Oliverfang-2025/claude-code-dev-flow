# Gemini CLI Tools Reference

> dev-flow Gemini CLI 适配层的工具映射。
> 由 using-dev-flow SKILL.md 加载，在整个会话期间有效。

## 工具映射表

| Claude Code | Gemini CLI | 说明 |
|-------------|-----------|------|
| `Skill("name")` | `activate_skill("name")` | Gemini 原生 skill 激活 |
| `Agent(type, prompt)` | Gemini 子 agent 支持（如可用） | 平台决定 |
| `TodoWrite` | 无原生工具 → 用 markdown checklist 追踪 | 内联 |
| `AskUserQuestion` | 直接输出问题，等待用户回复 | 无专属工具 |
| `EnterWorktree` | `git worktree add -b {branch} {path} && cd {path}` | 直接 git 命令 |
| `ExitWorktree` | `cd` 回主目录 + `git worktree remove` | 同上 |
| `Read`, `Write`, `Edit` | 原生文件操作 | 等价 |
| `Bash` | 原生 shell 工具 | 等价 |
| `Glob`, `Grep` | 原生搜索工具 | 等价 |

## Skill 加载

Gemini CLI 在会话开始时加载 skill 元数据。使用 `activate_skill("dev-flow:design")` 按需激活完整内容。

上下文文件通过 `GEMINI.md` 引用，Gemini 自动加载。

## 限制

- **并行 Agent**：取决于 Gemini CLI 版本，不可用时串行执行
- **MCP 工具**：取决于 Gemini 配置，不可用时降级为文件搜索
