# Codex Platform Tools Reference

> dev-flow Codex 适配层的工具映射、环境检测和降级规则。
> 由 using-dev-flow SKILL.md 加载，在整个会话期间有效。

## 工具映射表

Skills 中使用 Claude Code 工具名时，Codex 使用对应等效工具：

| Claude Code | Codex CLI | 说明 |
|-------------|-----------|------|
| `Skill("name")` | 直接 Read skill 文件路径并执行 | Codex 原生加载 skill |
| `Agent(type, prompt)` | `spawn_agent(prompt)` | 需 multi_agent=true |
| 多个 `Agent()` 并行 | 多个 `spawn_agent()` 调用 | 同上 |
| Agent 返回结果 | `wait_agent` | 等待子 agent 完成 |
| `TodoWrite` | `update_plan` | 任务追踪 |
| `AskUserQuestion` | 直接输出问题，等待用户下一条消息回复 | 无专属工具 |
| `EnterWorktree` | `git worktree add -b {branch} {path} && cd {path}` | 直接 git 命令 |
| `ExitWorktree` | `cd` 回主目录 + `git worktree remove` | 同上 |
| `Read`, `Write`, `Edit` | 原生文件工具 | 等价 |
| `Bash` | 原生 shell 工具 | 等价 |
| `Glob`, `Grep` | 原生搜索工具 | 等价 |

## 环境检测（Worktree / 沙箱）

运行以下三条只读 git 命令检测当前环境：

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

| Linked Worktree? | Detached HEAD? | 环境 | 行为 |
|---|---|---|---|
| No | No | 正常（Codex CLI / Claude Code） | 完整 worktree 创建流程 |
| Yes | Yes | Codex App 沙箱（workspace-write） | 跳过创建，handoff 模式 |
| Yes | No | Codex App 全权限 / 手动 worktree | 跳过创建，完整 finishing |
| No | Yes | 异常（手动 detached HEAD） | 创建 worktree，发出警告 |

## MCP 图谱工具降级

当 `get_minimal_context` / `query_graph` / `detect_changes` / `get_impact_radius` 等 MCP 图谱工具不可用时：

→ 跳过图谱辅助步骤，用 `Grep` 替代调用链追踪。

Phase 文件中已内含此降级模式（"如果图谱工具不可用，跳过本节"）。

## Multi-Agent 配置

4 专家并行审查需要 Codex multi-agent 支持。

用户需在 `~/.codex/config.toml` 添加：

```toml
[features]
multi_agent = true
```

**未配置时**：4 专家并行审查 → 降级为串行逐个执行（功能不丢，速度变慢）。

## Codex App Finishing

当沙箱阻止 branch/push 操作（detached HEAD in externally managed worktree），agent 应：

1. 确保所有工作已 stage + commit
2. 输出 handoff 信息给用户：
   - 建议的 branch name
   - 建议的 commit message
   - 建议通过 App 的 "Create branch" 或 "Hand off to local" 完成
3. 不尝试 `git checkout -b` 或 `git push`
