# Dev-Flow v2.0 设计文档

> ⚠️ **此方案未被采纳。** 实际 v2.0 采用多平台插件 + 子 skill 拆分 + superpowers 方法论内嵌方案。参见 `2026-05-14-dev-flow-multi-platform-plugin-design.md`。本文档保留作为设计历史参考。

> 日期：2026-04-26
> 状态：专家组审核完成，已修复 Critical/Important 问题
> 关联：基于现有 claude-dev-flow v1.0 原地升级

## 1. 目标

在现有 claude-dev-flow v1.0 基础上，新增全自动流水线能力：

- 从结构化设计文档出发，一键执行全流程（编码 → 测试 → 合并 → 提交）
- 多任务 DAG 依赖管理，按拓扑顺序串行执行（Claude Code 单会话限制）和顺序合并
- Docker 容器化环境隔离，每个任务独立端口和命名空间
- AI 自修复循环（编译失败/测试失败自动重试）
- 全量回归测试后自动打发布标签

**核心原则**：Claude Code 是调度器，Python 脚本是无状态工具箱。

## 2. 架构：双层模型

### 2.1 内容层（Markdown，保留 v1.0）

现有 `phases/`、`prompts/`、`state/`、`commands/` 原样保留。新增 `phases/13-auto.md` 作为全自动编排 phase。

### 2.2 工具层（Python，新增）

`scripts/` 目录下的无状态 CLI 工具，被 Claude Code 通过 Bash 调用。状态持久化在 `state/dag-state.json`。

### 2.3 模板层（新增）

`templates/` 目录提供目标 MES 项目的 Docker 化脚手架。

## 3. 项目结构

```
claude-dev-flow/
├── scripts/                         # 新增：Python 工具脚本
│   ├── dag.py                       # DAG 管理
│   ├── port_pool.py                 # 端口分配（含 socket 预检）
│   ├── worktree.py                  # Worktree 管理
│   ├── docker_env.py                # Docker 环境管理
│   ├── merger.py                    # 合并 + 回归
│   └── design_doc.py                # 设计文档工具（Markdown → JSON 转换）
├── templates/                       # 新增：Docker 模板
│   ├── docker-compose.template.yml  # MES 项目 docker-compose 模板
│   ├── Dockerfile.backend           # Spring Boot 后端 Dockerfile（含 wget）
│   ├── Dockerfile.frontend          # Vue 前端 Dockerfile
│   └── .env.template                # 环境变量模板
├── phases/                          # 保留：新增 13-auto.md
│   ├── 01-design.md ... 12-submit-learnings.md
│   └── 13-auto.md                   # 新增：全自动编排 phase
├── prompts/                         # 保留
├── commands/                        # 保留：新增 auto.md
│   ├── default.md ... submit-learnings.md
│   └── auto.md                      # 新增：/dev-flow:auto 命令
├── state/                           # 保留：新增 dag-state.json
│   ├── flow-state.md
│   ├── learnings.md
│   ├── metrics.md
│   └── dag-state.json               # 新增：DAG 状态持久化（原子写入 + 备份）
├── config.yaml                      # 新增：全局配置
├── SKILL.md                         # 修改：注册 Phase 13 + 命令
├── CLAUDE.md                        # 修改：补充 v2.0 说明
├── install.sh / install.ps1         # 修改：增加 scripts/ 和 templates/ 复制
├── requirements.txt                 # 新增：Python 依赖
└── pyproject.toml                   # 新增：Python 项目元数据
```

## 4. 使用模式

### 4.1 人工引导模式（与 v1.0 完全一致）

在 Claude Code 中使用斜杠命令：

```
/dev-flow:design 订单创建流程重构
/dev-flow:review
/dev-flow:implement
...
```

### 4.2 全自动模式（v2.0 新增）

准备好结构化设计文档后：

```
/dev-flow:auto designs/order-create-v2.json
```

Claude Code 自动执行：注册 DAG → 分配资源 → 启动环境 → AI 编码 → 测试 → 审查 → 合并 → 提交 → 学习捕获 → 清理。

**恢复模式**：如果任务之前失败，可以从失败点继续：

```
/dev-flow:auto --resume mes_order_create_v2
```

### 4.3 多任务批量模式

```
/dev-flow:auto designs/inventory-check-v1.json   # 先提交到 DAG
/dev-flow:auto designs/order-create-v2.json      # 再提交（声明依赖）
# 调度器按 DAG 拓扑序自动处理
```

### 4.4 设计文档生成

如果已有 v1.0 的 Markdown 设计文档，可自动转换为 v2.0 JSON 格式：

```bash
python scripts/design_doc.py convert PLAN/order-create-design.md -o designs/order-create-v2.json
python scripts/design_doc.py validate designs/order-create-v2.json
```

也支持交互式生成：

```bash
python scripts/design_doc.py init --interactive
```

## 5. Python 脚本接口

所有脚本是无状态 CLI 工具，读写 `state/dag-state.json`，JSON 输入输出，幂等，退出码语义（0=成功，1=业务错误，2=参数错误）。

### 5.0 状态文件完整性保障

所有 Python 脚本在读写 `dag-state.json` 时遵循以下规则：

- **原子写入**：先写入 `dag-state.json.tmp`，再 `os.replace()` 原子重命名为 `dag-state.json`（Windows 上使用 `MoveFileEx` 替代）
- **备份机制**：每次成功写入后，将前一份文件复制为 `dag-state.json.bak`
- **校验恢复**：读取前校验 JSON 完整性。如果 `dag-state.json` 损坏，从 `.bak` 恢复；如果两者都损坏，报错退出
- **文件锁**：写入时使用 `fcntl.flock`（Unix）或 `msvcrt.locking`（Windows）获取独占锁，防止多进程并发写入冲突

### 5.1 `scripts/dag.py` — DAG 管理

```bash
python scripts/dag.py add <design.json>              # 添加任务，检测环
python scripts/dag.py remove <function_id>            # 移除任务
python scripts/dag.py status                          # 打印 DAG 状态表
python scripts/dag.py next                            # 输出下一个可执行的任务 ID
python scripts/dag.py set-status <id> <status>        # 更新状态
python scripts/dag.py graph                           # 输出 ASCII/DOT 依赖图
python scripts/dag.py validate                        # 验证 DAG 一致性
python scripts/dag.py repair                          # 修复孤儿端口/不一致状态
```

### 5.2 `scripts/port_pool.py` — 端口分配

```bash
python scripts/port_pool.py alloc                     # 分配一组端口，输出 JSON（分配前 socket.bind() 预检可用性）
python scripts/port_pool.py release <fe> <be> <db>    # 释放端口
python scripts/port_pool.py status                    # 查看端口使用情况
python scripts/port_pool.py cleanup                   # 对比 JSON 状态与实际 Docker 容器，修复不一致
```

alloc 输出：`{"frontend": 3001, "backend": 8001, "db": 15432}`

### 5.3 `scripts/worktree.py` — Worktree 管理

```bash
python scripts/worktree.py create <function_id>       # 创建 worktree + 分支
python scripts/worktree.py remove <function_id>        # 清理 worktree + 分支（有未提交变更时拒绝，除非 --force）
python scripts/worktree.py remove <function_id> --force # 强制清理，删除前保存 dirty.patch 到 state/
python scripts/worktree.py list                        # 列出所有 worktree
python scripts/worktree.py generate-task <function_id> # 生成 TASK.md
```

### 5.4 `scripts/docker_env.py` — Docker 环境管理

```bash
python scripts/docker_env.py start <function_id> <fe_port> <be_port> <db_port>
python scripts/docker_env.py stop <function_id>
python scripts/docker_env.py status <function_id>
python scripts/docker_env.py generate-compose <function_id> <fe> <be> <db>
```

### 5.5 `scripts/merger.py` — 合并协调

```bash
python scripts/merger.py merge <function_id>           # 合并到 main + 启动主干环境 + 运行回归
python scripts/merger.py rollback <function_id>         # 回滚合并（git revert）+ 执行反向迁移 SQL
python scripts/merger.py verify                         # 在主干环境上运行全量回归 E2E 测试
```

**回滚策略说明**：
- 使用 `git revert` 创建反向提交，保留完整历史
- 多任务 DAG 中间任务回滚可能导致后续 revert 冲突——这是已知的局限
- 合并前记录 HEAD SHA，回滚时优先使用 `git revert -m 1 <merge-commit>` 定向撤销单个合并
- 数据库回滚使用反向迁移文件（`U<版本>__<描述>.sql`），不依赖 Flyway undo 命令（社区版不支持）

### 5.6 `scripts/design_doc.py` — 设计文档工具

```bash
python scripts/design_doc.py convert <markdown-design.md> -o <output.json>  # 从 v1.0 Markdown 提取 JSON
python scripts/design_doc.py validate <design.json>                          # 校验 JSON schema
python scripts/design_doc.py init --interactive                              # 交互式生成
python scripts/design_doc.py init --template                                # 从模板生成骨架
```

## 6. DAG 状态模型

### 6.1 状态文件 `state/dag-state.json`

```json
{
  "version": "1.0",
  "tasks": {
    "<function_id>": {
      "title": "任务标题",
      "status": "pending|running|success|merging|merged|failed",
      "depends_on": ["<dependency_id>"],
      "design_doc": "path/to/design.json",
      "worktree_path": null,
      "ports": null,
      "current_step": null,
      "retry_count": 0,
      "flow_state_path": null,
      "created_at": "ISO-8601",
      "updated_at": "ISO-8601"
    }
  },
  "port_allocations": {
    "3001": "<function_id>"
  }
}
```

### 6.2 任务状态机

```
pending → running → success → merging → merged
    ↑        ↘ failed    ↘ failed
    └──────────┘
```

- `pending`：已加入 DAG，等待前驱完成
- `running`：Worktree 已创建，AI 正在工作中
- `success`：全部测试通过，等待合并
- `merging`：正在合并到主干并执行回归
- `merged`：已成功合并
- `failed`：重试耗尽或人工取消
- **恢复转换**：`failed → pending`（通过 `--resume` 或 `dag.py set-status <id> pending`）

### 6.3 调度逻辑

```
每当有任务状态变更为 merged 或新任务加入：
  找出所有 pending 且前驱均为 merged 的节点
  按拓扑顺序依次分配资源（最大并行数可配置），将其状态改为 running
```

### 6.4 与 v1.0 flow-state 的映射

Phase 13-auto 在全自动模式下同步管理两套状态：

- **DAG 状态**（`dag-state.json`）：管理多任务的宏观调度（依赖、顺序、并行）
- **流程状态**（`PLAN/<flow-id>-flow-state.md`）：管理单任务内部的阶段进度

映射规则：
1. Phase 13 创建任务时，同步创建 `PLAN/<function_id>-flow-state.md`，在 `dag-state.json` 中记录 `flow_state_path`
2. 每个子步骤完成后，同时更新 flow-state（标记对应阶段完成）和 dag-state（更新 `current_step`）
3. Phase 10 的 Auto-Learning Consolidation 通过 flow-state 正常读取学习记录
4. 全自动模式额外在 dag-state 中记录重试轮次、失败类型、自修复策略等自动化特有信息

## 7. Docker 环境模板

### 7.1 `templates/docker-compose.template.yml`

```yaml
version: '3.8'
services:
  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    ports:
      - "${API_PORT}:8900"
    environment:
      - SPRING_DATASOURCE_URL=jdbc:postgresql://db:${DB_PORT}/mes_dev
      - SPRING_DATASOURCE_USERNAME=mes
      - SPRING_DATASOURCE_PASSWORD=mes_dev_pwd
      - SERVER_PORT=8900
    depends_on:
      db:
        condition: service_healthy
    healthcheck:
      test: ["CMD-SHELL", "wget -qO- http://localhost:8900/actuator/health || exit 1"]
      interval: 10s
      retries: 10
    volumes:
      - maven_repo:/root/.m2                       # Maven 依赖缓存

  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend
    ports:
      - "${FE_PORT}:3400"
    environment:
      - VUE_APP_API_BASE=http://localhost:${API_PORT}
    depends_on:
      - backend

  db:
    image: postgres:16
    ports:
      - "${DB_PORT}:5432"
    environment:
      - POSTGRES_DB=mes_dev
      - POSTGRES_USER=mes
      - POSTGRES_PASSWORD=mes_dev_pwd
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U mes"]
      interval: 5s
      retries: 5

volumes:
  pgdata:
  maven_repo:                                      # 持久化 Maven 本地仓库
```

### 7.2 容器隔离

- 每个 Worktree 对应独立的 docker-compose 项目名 `mes_feat_<function_id>`
- 端口动态分配：前端 3001-3999，后端 8001-8999，数据库 15432-16400
- 数据库、Redis 等服务通过项目名前缀隔离
- 禁止硬编码端口，所有配置通过环境变量注入

### 7.3 构建时间优化

- Maven 本地仓库通过 Docker 命名卷 `maven_repo` 持久化，首次构建后后续构建复用依赖缓存
- `Dockerfile.backend` 使用多阶段构建，分离依赖下载和编译阶段

## 8. Phase 13-auto：全自动编排

### 8.1 入口

`/dev-flow:auto <design_doc_path>` 或 `/dev-flow:auto`（无参数时提示输入路径）

支持 `--resume <function_id>` 从失败点恢复执行。

### 8.2 执行模式说明

Phase 13-auto **直接内联各 phase 的核心逻辑**，不通过 SKILL.md 调度器调用。具体方式：

- **读取 prompt 内容**：读取 `phases/06-implement.md` 等文件作为 prompt 上下文
- **绕过前置检查**：不执行 SKILL.md 第 4 步的前置条件验证（全自动模式由 DAG 状态保证执行顺序）
- **注入运行时上下文**：在 prompt 末尾追加端口、Worktree 路径、TASK.md 位置等运行时信息
- **独立状态管理**：使用 `dag-state.json` + `flow-state.md` 双状态跟踪（见 6.4 节）

### 8.3 执行步骤

```
步骤 1：注册任务
  python scripts/dag.py add <design_doc_path>
  检测依赖环 → 有则报错停止
  创建 flow-state 文件 PLAN/<function_id>-flow-state.md

步骤 2：分配资源
  python scripts/port_pool.py alloc → 端口组（分配前 socket 预检）
  python scripts/worktree.py create <function_id> → worktree 路径
  python scripts/worktree.py generate-task <function_id> → TASK.md

步骤 3：启动环境
  python scripts/docker_env.py start <function_id> <fe> <be> <db>
  等待所有容器 healthy（首次构建等待 build_timeout，增量等待 healthcheck_wait）

步骤 4：AI 编码循环
  将运行时上下文追加到 phases/06-implement.md 内容末尾，形成完整 prompt：
  ```
  ## 运行时上下文（由 /dev-flow:auto 注入）
  - Worktree 路径: <worktree_path>
  - 前端端口: <fe_port>, 后端端口: <be_port>, 数据库端口: <db_port>
  - 设计文档位置: <worktree_path>/TASK.md
  - 受影响模块: <affected_modules 列表>
  - 环境变量已设置: FE_PORT=<fe_port>, API_PORT=<be_port>, DB_PORT=<db_port>
  ```
  编译失败 → 根据错误日志修正（最多 3 轮）

步骤 5：测试
  执行 phases/08-e2e.md
  单元测试 + 集成测试 + E2E 测试
  失败 → 诊断 → 修复 → 重试（最多 3 轮）

步骤 6：代码审查
  执行 phases/07-code-review.md
  Critical 问题自动修复（最多 3 轮）
  合并前额外执行 git diff 实际冲突检测（与 affected_modules 声明对照）

步骤 7：合并
  python scripts/merger.py merge <function_id>
  合并到 main，启动主干环境，运行全量回归
  失败 → python scripts/merger.py rollback <function_id>

步骤 8：提交
  执行 phases/10-commit.md 原子提交逻辑
  更新 DAG 状态为 merged
  python scripts/port_pool.py release <fe> <be> <db>

步骤 9：学习捕获
  将全自动模式的执行经验写入 flow-state 的 learning 区块：
  - 重试轮次、失败类型、自修复策略
  - 编译/测试失败的具体错误模式和修复方法
  - 实际修改的模块列表（与声明的 affected_modules 对比）
  后续 Phase 10 的 Auto-Learning Consolidation 或 submit-learnings 可统一处理

步骤 10：清理
  python scripts/worktree.py remove <function_id>
  python scripts/docker_env.py stop <function_id>
```

### 8.4 恢复模式

当任务处于 `failed` 状态时，`/dev-flow:auto --resume <function_id>` 可以从失败点继续：

1. 读取 `dag-state.json` 中该任务的 `current_step`
2. 从 `current_step` 开始继续执行（跳过已完成的步骤）
3. 如果环境已关闭，重新启动
4. 状态从 `failed` 转为 `running`

### 8.5 异常处理

- 任何步骤重试耗尽：标记 failed，记录 `current_step`，输出简要报告
- 用户中断：清理已分配资源（端口、容器），保留 worktree 和代码（不自动删除）
- 编译失败：读取错误输出 → 修正代码 → 重试（最多 3 轮）
- 测试失败：诊断失败原因 → 修复 → 重试（最多 3 轮）
- 合并冲突：将冲突文件送入 AI 解决
- 环境不稳定导致 E2E 间歇性失败：区分"代码 bug"和"环境抖动"（连续 2 次相同断言失败 = 代码 bug，不同断言失败 = 环境抖动，额外允许 2 轮重试）

## 9. 设计文档 Schema

每个功能需求必须按以下 JSON schema 提交：

```json
{
  "function_id": "mes_order_create_v2",
  "title": "订单创建流程重构",
  "depends_on": ["mes_inventory_check_v1"],
  "description": "详细的业务描述、接口定义、UI 组件树、状态机流转等",
  "affected_modules": [
    "src/main/java/com/mes/service/OrderService.java:createOrder",
    "frontend/src/views/OrderCreate.vue"
  ],
  "test_scenarios": {
    "normal": ["正常场景描述"],
    "exception": ["异常场景描述"],
    "boundary": ["边界场景描述"]
  },
  "migrations_required": true,
  "special_env": null
}
```

字段要求：
- `affected_modules` 为**最小预期范围**，AI 可扩展但需记录扩展理由（与实际 git diff 对比）。合并前执行双重冲突检测：声明式（两个任务的 affected_modules 重叠）+ 实际（`git diff --check` 检测文件级冲突）
- `test_scenarios` 至少包含正常、异常、边界各一条
- `depends_on` 指明依赖的 function_id，空数组表示无依赖

## 10. 配置文件 `config.yaml`

```yaml
scheduler:
  max_parallel: 3
  max_retries: 3
  timeout_minutes: 60                    # 全流程超时（单任务从开始到合并完成）
  build_timeout_minutes: 15              # Docker 构建 + 首次启动超时
  healthcheck_wait_seconds: 120          # 增量启动等待时间

docker:
  compose_template: templates/docker-compose.template.yml
  frontend_port_range: [3001, 3999]
  backend_port_range: [8001, 8999]
  db_port_range: [15432, 16400]

project:
  tech_stack: "spring-boot-2.5 + java-8 + mybatis + vue-2.7 + element-ui + postgresql-16"
  main_branch: "main"
  worktree_base: "../worktrees"

notifications:
  webhook_url: ""
  report_interval_minutes: 60
```

## 11. 安装脚本变更

`install.sh` / `install.ps1` 需要增加：

```bash
# install.sh 新增逻辑（示例）

# 复制 Python 脚本
mkdir -p "${TARGET}/scripts"
cp "${SCRIPT_DIR}/scripts/"*.py "${TARGET}/scripts/"

# 复制 Docker 模板
mkdir -p "${TARGET}/templates"
cp "${SCRIPT_DIR}/templates/"* "${TARGET}/templates/"

# config.yaml: 仅首次安装复制，已有则保留（保护本地配置）
if [ ! -f "${TARGET}/config.yaml" ]; then
    cp "${SCRIPT_DIR}/config.yaml" "${TARGET}/"
fi

# dag-state.json: 仅创建空初始结构（与 learnings/metrics 同等保护策略）
if [ ! -f "${TARGET}/state/dag-state.json" ]; then
    echo '{"version":"1.0","tasks":{},"port_allocations":{}}' > "${TARGET}/state/dag-state.json"
fi

# Python 可用性检查
if ! command -v python3 &> /dev/null; then
    echo "⚠ Python 3.8+ 未找到。v1.0 人工模式正常可用，v2.0 全自动模式需要 Python。"
fi
```

PowerShell 版本逻辑相同。

## 12. `commands/auto.md` 完整模板

```markdown
---
owner: "mes-team"
source: "dev-flow-commands"
name: Dev-Flow Auto
description: "全自动流水线：从设计文档一键执行编码→测试→合并→提交"
phase: "13-auto"
version: "2.0.0"
---

# /dev-flow:auto — 全自动流水线

$ARGUMENTS

## 用法

- `/dev-flow:auto <design_doc_path>` — 提交设计文档并执行全自动流水线
- `/dev-flow:auto` — 无参数时提示输入设计文档路径
- `/dev-flow:auto --resume <function_id>` — 从失败点恢复执行

## 执行方式

读取并执行 `.claude/skills/dev-flow/phases/13-auto.md` 中的全部步骤。
不经过 SKILL.md 标准执行流程，直接内联各子 phase 逻辑。
```

## 13. 分批交付路线图

### 批次 1：基础设施（最小可用）

**目标**：能在隔离环境里启动一个 MES 任务。

| 组件 | 文件 |
|------|------|
| 端口池（含 socket 预检） | `scripts/port_pool.py` |
| Worktree 管理（含 --force 保护） | `scripts/worktree.py` |
| Docker 模板 | `templates/*` |
| Docker 管理 | `scripts/docker_env.py` |
| 设计文档工具 | `scripts/design_doc.py` |
| 配置文件 | `config.yaml` |
| 安装更新 | `install.sh` / `install.ps1` |
| Python 依赖 | `requirements.txt` / `pyproject.toml` |

验证：手动运行各脚本，确认 worktree 创建、端口分配（含冲突检测）、容器启动正常。

### 批次 2：DAG + 全自动 phase

**目标**：`/dev-flow:auto designs/xxx.json` 能一键跑通。

| 组件 | 文件 |
|------|------|
| DAG 管理（含 repair） | `scripts/dag.py` |
| 合并器（含反向迁移） | `scripts/merger.py` |
| 全自动 phase | `phases/13-auto.md` |
| 命令注册 | `commands/auto.md` |
| DAG 状态（原子写入 + 备份） | `state/dag-state.json` |
| SKILL.md 更新 | `SKILL.md` |

验证：准备简单设计文档 JSON，执行 `/dev-flow:auto`，确认端到端跑通。测试恢复模式。

### 批次 3：多任务 + 学习 + 冲突检测

**目标**：多个有依赖的任务按拓扑顺序串行执行，自动合并。

- 调度逻辑增强：Phase 13 循环调用 `dag.py next` 获取下一个可执行任务，逐个处理
- 合并器增强：按 DAG 拓扑序自动合并，每次合并后跑回归
- 注：Claude Code 单会话串行处理，"并行"是指多个 worktree 可同时存在（不同状态），但 AI 编码逐一进行
- 双重冲突检测：声明式（affected_modules）+ 实际（git diff）
- learnings 集成：全自动模式经验（含重试/修复记录）自动沉淀到 flow-state → learnings
- metrics 集成：记录自动模式的执行度量（含构建时间、重试次数）

验证：提交 3 个有依赖关系的任务，确认拓扑顺序执行 + 顺序合并正确。

### 批次 4：监控 + 告警

**目标**：运维可见性。

- `scripts/monitor.py`：状态查询、健康报告
- Webhook 告警：任务失败时通知钉钉/飞书/Slack
- DAG 可视化：`dag.py graph` 输出 ASCII 依赖图

## 14. AI Agent 约束（注入到全自动模式）

当 `/dev-flow:auto` 执行编码阶段时，必须遵守：

- 所有端口从环境变量 `${FE_PORT}`, `${API_PORT}` 读取
- 数据库变更使用 Flyway 迁移，版本号从当前最大版本 +1
- **迁移回滚**：使用反向迁移文件 `U<版本>__<描述>.sql`（不依赖 Flyway undo 命令，社区版不支持）
- 不得硬编码密钥或连接串
- `affected_modules` 为最小预期范围，允许扩展但需记录理由
- 编译/测试失败时读取错误输出、修正代码、重试（最多 3 轮）

## 15. MES 系统特别注意事项

- 设备模拟器：测试环境必须配备高保真硬件模拟器，支持故障注入
- 性能测试：合并后全量回归需包含关键场景性能基线（如"创建订单" P95 < 500ms）
- 安全扫描：静态分析（SonarQube 等）必须通过才视为成功
- 迁移安全：所有数据库迁移在合并时验证 Dry-run

## 16. 向后兼容

- v1.0 的所有 `/dev-flow:*` 命令保持不变
- 现有 phase 文件不被修改（仅新增 13-auto.md）
- 现有 `state/learnings.md`、`state/metrics.md` 数据保留
- `config.yaml` 为可选文件，缺失时使用内置默认值
- Python 不可用时，v1.0 的人工模式正常工作
- `dag-state.json` 与 learnings/metrics 同等保护策略（已有真实数据时不覆盖）

## 附录 A：专家组审核修复记录

| # | 严重度 | 问题 | 修复措施 |
|---|--------|------|----------|
| C1 | Critical | Phase 13 前置检查冲突 | 新增 Section 8.2 执行模式说明，直接内联绕过 SKILL.md 调度 |
| C2 | Critical | Docker 健康检查用 curl | 改用 wget（Alpine 自带），见 Section 7.1 |
| C3 | Critical | Flyway undo 社区版不支持 | 改用反向迁移文件 `U<版本>__*.sql`，见 Section 14 |
| C4 | Critical | failed 状态无恢复路径 | 增加 `failed → pending` 恢复转换 + `--resume` 模式，见 Section 6.2、8.4 |
| C5 | Critical | dag-state.json 并发/损坏 | 原子写入 + 备份 + 校验恢复 + 文件锁，见 Section 5.0 |
| C6 | Critical | 双状态体系割裂 | 定义 flow-state 映射规则，Phase 13 同步创建和更新两套状态，见 Section 6.4 |
| I1 | Important | 端口分配非原子 | 增加 `dag.py repair` 命令，见 Section 5.1 |
| I2 | Important | 端口池不检测外部占用 | alloc 时 socket.bind() 预检 + cleanup 命令，见 Section 5.2 |
| I3 | Important | Maven 构建超时不够 | 增加 build_timeout_minutes，挂载 .m2 卷缓存，见 Section 7.3、10 |
| I4 | Important | worktree 清理丢未提交代码 | 增加 --force 标志 + dirty.patch 备份，见 Section 5.3 |
| I5 | Important | 设计文档 JSON 需手写 | 新增 design_doc.py 工具（convert/validate/init），见 Section 4.4、5.6 |
| I6 | Important | affected_modules 声明式检测不够 | 双重检测：声明式 + git diff，见 Section 9 |
| I7 | Important | 自动学习沉淀路径未定义 | 新增 Step 9 学习捕获，见 Section 8.3 |
| I8 | Important | auto.md 模板缺失 | 补充完整 frontmatter 模板，见 Section 12 |
| I9 | Important | 安装脚本细节缺失 | 补充完整 bash 逻辑示例，见 Section 11 |
| I10 | Important | git revert 多任务回滚限制 | 明确记录回滚策略及局限，见 Section 5.5 |
