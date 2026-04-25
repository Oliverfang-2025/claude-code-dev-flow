# Claude Dev-Flow

MES 开发全流程编排 skill for Claude Code。

将 14 步开发流程封装为 10 个子命令，从需求设计到代码提交全流程自动化。

## 安装

```bash
# 方式 1: npx（推荐）
npx claude-dev-flow install

# 方式 2: 从源码
git clone https://github.com/your-org/claude-dev-flow.git
cd claude-dev-flow

# Linux/Mac
./install.sh

# Windows
powershell -ExecutionPolicy Bypass -File install.ps1
```

安装后文件位于：
- Skill 文件：`.claude/skills/dev-flow/`（项目级）或 `~/.claude/skills/dev-flow/`（全局）
- Command 文件：`.claude/commands/dev-flow/`（项目级）或 `~/.claude/commands/dev-flow/`（全局）

> **注意**：Command 文件用于注册 `/dev-flow:*` 冒号子命令。如果缺失，输入 `/dev-flow:design` 会报 "Unknown command"。

## 更新

```bash
npx claude-dev-flow@latest install    # 覆盖安装最新版
```

## 使用

在 Claude Code 中输入命令：

```
# 查看进度和可用命令
/dev-flow

# 开始新功能 — 交互式产出设计文档
/dev-flow:design 晶圆仓储全量重构
```
# 开始新功能 — 交互式产出设计文档
/dev-flow:design 晶圆仓储全量重构

# 专家组评审设计文档
/dev-flow:review

# 基于设计文档产出全量测试文档
/dev-flow:test-doc

# 基于设计文档产出实施计划
/dev-flow:plan

# 创建隔离 worktree
/dev-flow:worktree

# 按计划执行代码修改
/dev-flow:implement

# 专家组代码评审（自动+手动双模式）
/dev-flow:code-review
/dev-flow:code-review --scope=full

# 全量 E2E 测试
/dev-flow:e2e

# 合并 worktree + 三轮 review + e2e
/dev-flow:merge-verify

# Git 提交（不自动 push）
/dev-flow:commit

# 提交学习数据到仓库（Phase 10 后自动提示）
/dev-flow:submit-learnings

# 检查并安装更新
/dev-flow:update
## 流程概览

### 快速入口

| 场景 | 命令 |
|------|------|
| 新功能开发 | `/dev-flow:design 需求描述` |
| 只想 code-review | `/dev-flow:code-review` |
| 只想跑 E2E | `/dev-flow:e2e` |
| 只想提交代码 | `/dev-flow:commit` |
| 查看当前进度 | `/dev-flow`（无参） |

### 流程图

```
01-design ──→ 02-review ──→ 03-test-doc ──→ 04-plan ──→ 05-worktree
                                                               │
                                                               ▼
10-commit ←── 09-merge-verify ←── 08-e2e ←── 07-code-review ←── 06-implement
```

## 设计文档模板

设计文档整合了软件需求文档 8 大要点：

1. **背景和目标** — 含量化成功标准
2. **业务流程** — 场景总览 + 逐场景主流程/异常/边界 + 状态机
3. **功能说明** — 含输入输出 JSON 数据样本
4. **数据定义** — 含数据来源/去向/闭环验证 SQL
5. **规则和约束** — 业务规则/权限/次数限制/系统约束
6. **边界和范围** — IN SCOPE/OUT OF SCOPE/P0-P2 优先级
7. **验收标准** — 功能/性能/安全量化指标
8. **优先级和版本** — 开发排布/人员分工/版本计划

附加：API 设计、后端分层、前端线框图、变更影响分析、DB 脚本

## 专家组 Review

4 个专家 Agent 并行 review：

| 专家 | Review 重点 |
|------|-----------|
| mes-architect | 架构、跨模块依赖、事务边界、状态机 |
| mes-backend | MyBatis、Service、乐观锁、NPE、编码规范 |
| mes-frontend | Vue 组件、API、权限、字典、表单状态 |
| mes-database | DDL 幂等、索引、约束、SQL 注入、迁移安全 |

## 文件结构

```
claude-dev-flow/
├── SKILL.md                # 主控 skill
├── phases/                 # 10 个阶段指令
│   ├── 01-design.md
│   ├── 02-review.md
│   ├── 03-test-doc.md
│   ├── 04-plan.md
│   ├── 05-worktree.md
│   ├── 06-implement.md
│   ├── 07-code-review.md
│   ├── 08-e2e.md
│   ├── 09-merge-verify.md
│   └── 10-commit.md
├── commands/               # Slash command 入口（注册 /dev-flow:* 子命令）
│   ├── default.md          # /dev-flow 无参调用
│   ├── design.md           # /dev-flow:design
│   ├── review.md           # /dev-flow:review
│   ├── test-doc.md         # /dev-flow:test-doc
│   ├── plan.md             # /dev-flow:plan
│   ├── worktree.md         # /dev-flow:worktree
│   ├── implement.md        # /dev-flow:implement
│   ├── code-review.md      # /dev-flow:code-review
│   ├── e2e.md              # /dev-flow:e2e
│   ├── merge-verify.md     # /dev-flow:merge-verify
│   ├── commit.md           # /dev-flow:commit
│   ├── update.md           # /dev-flow:update
│   └── submit-learnings.md # /dev-flow:submit-learnings
├── prompts/                # 模板文件
│   ├── design-template.md
│   ├── test-doc-template.md
│   ├── plan-template.md
│   ├── review-architect.md
│   ├── review-backend.md
│   ├── review-frontend.md
│   └── review-database.md
├── state/
│   └── flow-state.md       # 状态追踪模板
├── install.sh
├── install.ps1
├── package.json
└── CHANGELOG.md
```

## 许可证

MIT
