# 配置填写向导

新手优先从 `.dev-flow/minimal-java.md`、`.dev-flow/minimal-python.md` 或 `.dev-flow/minimal-node.md` 开始。复制成 `.dev-flow/config.md` 后，只需要 5 个字段即可运行 doctor 和 quick/lite 流程。

## 最小 5 字段

| 字段 | 填什么 | 示例 |
|------|--------|------|
| `project.name` | 项目短名，用于分支、提交和报告 | `inventory-service` |
| `project.default_branch` | 默认集成分支 | `main` / `master` / `develop` |
| `stack.language` | 主后端语言 | `java` / `python` / `typescript` / `javascript` |
| `build.backend_full` | 能在项目根目录复跑的构建或测试命令 | `mvn clean test` / `python -m pytest` / `npm test` |
| `paths.plan_dir` | dev-flow 设计、计划、状态文件目录 | `PLAN/` |

## 选择模板

```bash
mkdir -p .dev-flow PLAN
cp .claude/skills/dev-flow/.dev-flow/minimal-python.md .dev-flow/config.md
```

PowerShell：

```powershell
New-Item -ItemType Directory -Force -Path .dev-flow, PLAN | Out-Null
Copy-Item .claude\skills\dev-flow\.dev-flow\minimal-python.md .dev-flow\config.md
```

然后替换：

```yaml
project:
  name: "inventory-service"
build:
  backend_full: "python -m pytest"
```

## 何时升级到完整模板

最小模板适合 quick/lite 入门和纯代码项目。需要以下能力时，再把 `.dev-flow.config.example.md` 中对应段落复制进 `.dev-flow/config.md`：

| 需要 | 增加字段 |
|------|----------|
| DB schema 预检 | `db.*` |
| 前端 lint/E2E | `stack.frontend`、`build.frontend_lint`、`e2e.*` |
| 权限三点一致 | `permissions.*` |
| 多环境 | `environments.*` |
| 安全扫描 | `security.scan_tools` |
| 行业/技术 pattern | `patterns_enabled` |

## doctor

```bash
python scripts/dev_flow_doctor.py --config .dev-flow/config.md
```

如果 `{{your_backend_full}}` 还没替换，doctor 会因为命令不可执行而失败。先改成项目真实命令再运行。
