---
owner: "mes-team"
source: "claude-dev-flow"
name: "dev-flow"
description: "MES 开发全流程编排：设计→评审→测试文档→计划→worktree→实现→review→e2e→合并→提交"
version: "1.0.0"
---

# Dev-Flow: MES 开发全流程编排

> 使用 `/dev-flow:{阶段名}` 触发对应阶段。支持 10 个阶段，通过 flow-state 文件追踪进度。

## 触发方式

用户输入 `/dev-flow:{phase}` 或 `/dev-flow:{phase} {参数}`。

支持的阶段:

| 命令 | 阶段 | 前置阶段 |
|------|------|---------|
| `/dev-flow:design {需求描述}` | 交互式产出设计文档 | 无 |
| `/dev-flow:review` | 专家组评审 | design |
| `/dev-flow:test-doc` | 产出测试文档 | review |
| `/dev-flow:plan` | 产出实施计划 | test-doc |
| `/dev-flow:worktree` | 创建隔离 worktree | plan |
| `/dev-flow:implement` | 执行代码修改 | worktree |
| `/dev-flow:code-review` | 专家组代码评审 | implement（自动）或任意阶段（手动） |
| `/dev-flow:e2e` | 全量 E2E 测试 | code-review |
| `/dev-flow:merge-verify` | 合并 + 三轮验证 | e2e |
| `/dev-flow:commit` | Git 提交 | merge-verify |
| `/dev-flow:update` | 检查并安装更新 | 无（独立命令） |
| `/dev-flow:submit-learnings` | 提交学习数据到仓库 | commit |

## 执行流程

1. **解析参数** — 提取阶段名（第一个冒号后的词）和剩余参数
2. **查找或创建 flow-state**:
   - 扫描 `PLAN/` 目录下所有 `*-flow-state.md` 文件
   - 如果找到未完成的 flow-state → 读取当前进度，继续
   - 如果是 `design` 阶段且无活跃 flow-state → 创建新的
   - 如果找不到且不是 `design` → 提示先执行 `/dev-flow:design`
3. **前置检查** — 验证前置阶段状态为 `completed`（code-review 除外）
4. **加载 phase 文件** — Read 本 skill 目录下 `phases/{NN}-{phase}.md`，按其中指令执行
5. **加载 prompt 模板** — 根据 phase 需要，Read `prompts/` 下对应模板
6. **执行阶段任务** — 严格按 phase 文件中的步骤执行
7. **更新 flow-state** — 完成后更新 PLAN/ 下的 flow-state 文件
8. **提示下一步** — 输出当前阶段完成信息和下一步建议命令

## flow-state 文件命名

格式: `PLAN/YYYYMMDD_NN_xxx-flow-state.md`

- `YYYYMMDD`: 创建日期
- `NN`: 当日序号
- `xxx`: 功能简称

## 特殊规则

- `/dev-flow:code-review` 可在任意阶段触发（手动模式），不要求前置阶段完成
- `/dev-flow:design` 总是创建新的 flow-state（新任务）
- 阶段依赖不满足时，提示用户先完成前置阶段，列出缺失的阶段
- 如果用户坚持跳过前置，经确认后可继续（标记 skipped）

## 与现有 skill 的集成

| dev-flow 阶段 | 复用的现有 skill/agent | 说明 |
|--------------|----------------------|------|
| design | brainstorming 交互模式 | 逐问题确认需求 |
| design | ui-ux-pro-max 设计智能 | UI/UX 设计系统生成（风格、配色、字体、交互模式） |
| design | prompts/design-template.md | 产出文档骨架 |
| review | mes-architect agent | 架构 review |
| review | mes-backend agent | 后端 review |
| review | mes-frontend agent | 前端 review |
| review | mes-database agent | 数据库 review |
| test-doc | prompts/test-doc-template.md | 测试文档模板 |
| plan | prompts/plan-template.md | 实施计划模板 |
| plan | writing-plans skill | 计划编写方法论 |
| worktree | using-git-worktrees skill | worktree 创建 |
| implement | executing-plans skill | 计划执行 |
| code-review | prompts/review-*.md | review 上下文模板 |
| code-review | requesting-code-review skill | review 发起 |
| e2e | e2e-test skill (Phase 0-7) | E2E 全流程 |
| merge-verify | finishing-a-development-branch | 分支合并 |
| commit | CLAUDE.md 提交策略 | 原子提交拆分 |

## 阶段依赖关系图

```
01-design ──→ 02-review ──→ 03-test-doc ──→ 04-plan ──→ 05-worktree
                                                               │
                                                               ▼
10-commit ←── 09-merge-verify ←── 08-e2e ←── 07-code-review ←── 06-implement
                  │    │              │             │
                  │    └── review ──→ 修复 ──→ 重跑 ─┘
                  └── e2e 失败 ──→ 修复 ──→ 重跑 ────┘
```

## 错误处理

- 阶段执行失败 → flow-state 标记 `failed`，记录错误信息
- 编译失败 → Stop-and-replan，不硬推
- Review 有 Critical → 自动修复最多 3 轮，仍失败则暂停等待用户决策
- E2E 测试失败 → 自动诊断 + 修复 + 重跑最多 3 次
- 合并冲突 → 列出冲突文件，暂停等待手动解决

## 自动学习机制

dev-flow 具备自我优化能力，每次流程执行后自动学习。

### 学习维度

| 维度 | 存储 | 作用 |
|------|------|------|
| Phase 执行经验 | `state/learnings.md` | 每个 Phase 启动时加载，避坑 |
| 业务/编码知识 | `.project-knowledge/` | 跨项目知识沉淀 |
| 模板自优化 | `prompts/*.md` | 问题模式 ≥3 次自动固化到模板 |
| 流程度量 | `state/metrics.md` | 阶段耗时、失败率、迭代次数 |

### 学习触发点

```
每个 Phase 完成时 → 捕获本次经验到 flow-state 的 learning 区块
Phase 10 完成时 → 执行学习汇总:
  1. 合并去重 → state/learnings.md
  2. 模板自优化检查（问题 ≥3 次 → 固化到模板）
  3. 同步业务知识 → .project-knowledge/
  4. 度量数据 → state/metrics.md
```

### 学习应用方式

- **Phase 启动时**：读取 `state/learnings.md`，作为额外上下文加载
- **Review 时**：加载历史常见问题模式，纳入 review checklist
- **E2E 时**：加载历史常见失败模式，作为必测项

### 增量去重规则

写入 learnings.md 前必须执行语义比对：
1. 相同语义 → 跳过
2. 部分重叠 → 合并
3. 全新内容 → 追加
4. 冲突内容 → 以新替旧

### 变更管理流程（全量 PR 模式）

所有学习数据和模板变更通过 PR 提交到 dev-flow 仓库，团队共享。

```
Phase 10 完成后:
  → 自动提示: "积累了 N 条新经验，是否提交到仓库？"
  → 用户确认 → 执行 /dev-flow:submit-learnings:
      1. 检测变更文件（learnings / metrics / prompts）
      2. 创建分支: learning/YYYYMMDD-{flow-id}
      3. 复制变更 + commit + push
      4. 创建 PR 到 main
  → 团队 review → merge

团队成员获取更新:
  → /dev-flow:update
      1. 检查远程版本 vs 本地版本
      2. 显示 CHANGELOG
      3. 用户确认 → git pull + 重新安装
      4. 保留本地 learnings/metrics 数据
```

| 变更类型 | 管理方式 | 审批人 |
|---------|---------|--------|
| 学习数据（learnings/metrics） | PR: `learning/` 分支 | 团队 lead |
| 模板优化（prompts/） | PR: `learning/` 分支（同上） | 团队 lead |
| Phase/SKILL 代码变更 | PR: `feature/` 分支 | 团队 lead |
| 紧急修复 | 直接 push main（仅限授权人） | 授权人 |

## 上游 Skill 依赖

dev-flow 以下阶段在运行时调用上游 skill，**不嵌入上游逻辑**。上游 skill 更新后自动生效，无需同步。

| dev-flow 阶段 | 调用的上游 skill | 调用方式 |
|--------------|-----------------|---------|
| 01-design | brainstorming | Skill("brainstorming") |
| 01-design | ui-ux-pro-max | Skill("ui-ux-pro-max:ui-ux-pro-max") |
| 04-plan | writing-plans | Skill("writing-plans") |
| 05-worktree | using-git-worktrees | Skill("using-git-worktrees") |
| 06-implement | executing-plans | Skill("executing-plans") |
| 07-code-review | requesting-code-review | Skill("requesting-code-review") |
| 08-e2e | e2e-test | Skill("e2e-test") |
| 09-merge-verify | finishing-a-development-branch | Skill("finishing-a-development-branch") |

**依赖要求**: 上述上游 skill 必须已安装在项目中（`.claude/skills/` 或 `.claude/plugins/`）。

## 版本

当前版本: 1.0.0
安装路径: `.claude/skills/dev-flow/`
