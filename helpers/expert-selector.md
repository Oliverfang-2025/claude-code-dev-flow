# Expert Selector（专家动态选择器）

> dev-flow v2.3.0：专家不再固定全员上，按 **phase × preset × config × 改动面** 动态选子集。
> 本文件是专家选择规则的真源。`phases/02-review.md`、`phases/07-code-review.md`、`phases/08-merge-verify.md` 在 dispatch 专家前必须读取本文件。

## 为什么动态选

固定全员上的问题：10 个专家每次都跑，慢、贵、且大部分视角与当前改动无关（纯后端改动派前端专家是浪费）。动态选保证**每个派出的专家都和改动强相关**，同时通过固定基底保证不漏关键视角。

## 角色池（10 角色 + 1 横切）

| 类别 | 角色 | 模板 | 启用条件 |
|------|------|------|----------|
| 管理视角 | 企业 CTO | `prompts/review-cto.md` | 仅 Phase 02 |
| 管理视角 | 资深产品经理 | `prompts/review-pm.md` | 仅 Phase 02 |
| 架构视角 | 架构师专家 | `prompts/review-architect.md` | Phase 02 / 07 / 08 |
| 技术域 | 后端开发专家 | `prompts/review-backend.md` | 按改动面 |
| 技术域 | 前端开发专家 | `prompts/review-frontend.md` | 按改动面 |
| 技术域 | 数据库专家 | `prompts/review-database.md` | 按改动面 |
| 运维视角 | 部署运维专家 | `prompts/review-devops.md` | 有部署/配置/迁移变更时 |
| AI 视角 | 资深 AI 架构师 | `prompts/review-ai-architect.md` | `config.ai.enabled: true` |
| AI 视角 | 资深 AI 应用专家 | `prompts/review-ai-application.md` | `config.ai.enabled: true` |
| AI 视角 | 资深 AI 部署专家 | `prompts/review-ai-deployment.md` | `config.ai.enabled: true` |
| 横切质量 | 质量审计 | `prompts/review-audit.md` | 所有项目默认（横切维度，不计入 10 角色） |

## config 开关

| 配置 | 作用 | 未配置时 |
|------|------|----------|
| `config.ai.enabled: true` | 启用 3 个 AI 角色 + `ai/*` patterns + AI-Q 检查点 | AI 角色零干扰，非 AI 项目行为不变 |
| `config.patterns_enabled` 含 `ai/*` 或 `ai/<pattern>` | 加载对应 AI pattern 与 `ai/gates.md` | 不加载 AI 领域规则 |

**关键**：AI 角色只在 `ai.enabled: true` 时进入候选池；非 AI 项目完全感知不到 AI 角色。

## Phase 02（design review）选择矩阵

**固定基底**：CTO + PM + architect + audit（管理 + 架构 + 质量把关设计方向）

**技术域**（按设计文档涉及的层动态追加）：

| 设计涉及 | 追加专家 |
|----------|----------|
| 后端 API / 服务层 / 业务逻辑 | backend |
| 前端页面 / 交互 / 路由 | frontend |
| 表结构 / DDL / 索引 / 迁移 | database |

**AI**（`ai.enabled: true` 时追加）：ai-architect（设计阶段 AI 架构最关键）

| preset | 专家集 |
|--------|--------|
| quick | 跳过 Phase 02 |
| standard | 基底 + 技术域（按设计）+（ai-architect if ai.enabled），1 轮 |
| full | 同 standard，但跑 **2 轮**：第 1 轮全派出 → 修复 → 第 2 轮交叉验证 |

## Phase 07（code review）选择矩阵

**固定基底**：architect + audit（架构一致性 + 质量横切）

**技术域**（按 `git diff` 涉及的层动态追加）：

| diff 涉及 | 追加专家 |
|-----------|----------|
| 后端代码（service/mapper/controller/domain） | backend |
| 前端代码（views/api/router/components） | frontend |
| DDL / SQL / mapper XML | database |
| 部署 / 配置 / 环境 / CI / Dockerfile / migration 脚本 | devops |

**AI**（`ai.enabled: true` 时按 diff 追加）：

| diff 涉及 | 追加专家 |
|-----------|----------|
| Prompt / LLM 调用 / 输出解析 | ai-application |
| RAG / Agent 架构 / 模型选型 / 上下文管理 | ai-architect |
| 推理服务 / 模型部署 / 监控漂移 | ai-deployment |

| preset | 专家集 |
|--------|--------|
| quick | **1 视角**（最相关的单一技术域，或 audit） |
| standard | 基底 + 技术域（按 diff）+ devops（若有部署变更）+ AI（若 ai.enabled 且 diff 相关） |
| full | 同 standard，全员相关专家 + Critical 自动修复后再 1 轮抽查 |

**手动 scope 变体**：

| `--scope` | 专家集 |
|-----------|--------|
| `design` | audit + architect + database |
| `full` | 所有相关专家 |
| `code`（默认） | 按 diff 动态选 |

## Phase 08（merge-verify）选择

Phase 08 是机械验证 phase（合并 → 编译验证 → 列变更 → 清理 worktree 链接），**不开并行专家 panel**（PR1 已移除冗余的合并后二次 review）。

PR2 追加：合并后做一次 **devops 视角的部署可达性核查**（单视角 checklist，见 `phases/08-merge-verify.md`），聚焦"合并后的代码能否部署"，不是恢复完整 review panel。

- diff 无部署 / 配置 / 迁移相关变更 → 跳过该核查并在 flow-state 记录原因
- 有相关变更 → 跑 devops checklist

## 选择执行流程

每个 review phase 调度专家时：

1. **读 config** → `ai.enabled` 决定 AI 角色是否进入候选池
2. **读 phase + preset** → 确定固定基底 + 轮次
3. **分析改动面** → 设计文档（02）/ `git diff`（07/08）确定技术域与 AI 子集
4. **组合最终专家列表** → 去掉与改动无关的角色
5. **并行 dispatch** → 每个专家 Read 自己的 `prompts/review-{role}.md` + 上下文
6. **记录到 flow-state** → 实际派出的专家清单 + 选择依据（哪些角色被排除及原因）

## 边界与降级

| 情况 | 行为 |
|------|------|
| 改动面无法判断（空 diff / 无设计文档） | 退回基底 + audit，记录"改动面未知，仅基底审查" |
| config 缺失 `ai.enabled` | 视为 false，AI 角色不参与 |
| 某角色模板文件缺失 | WARN 并跳过该角色，不阻断其他专家 |
| 并行 agent 不可用（平台限制） | 串行执行选中的专家，不缩减专家集 |
