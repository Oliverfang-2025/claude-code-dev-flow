# 半导体封测（OSAT）行业使用边界

> 行业适配指南 — 适用于在半导体封测/制造行业使用 dev-flow 的项目。
> 配套插件包：`patterns/semicon/`（通过 `config.patterns_enabled` 启用）。

## 这份文档解决什么

dev-flow 是通用开发流程框架，不是封测 MES/CIM。封测项目能用 dev-flow 做什么、不能做什么、怎么用才不踩坑——本指南给出明确边界与落地路径。

## 适用边界（dev-flow 能做好的）

dev-flow 适合封测项目中**低领域复杂度的 Web 模块**：

| 适用场景 | 例子 |
|---------|------|
| 主数据维护 | 客户主档/设备主档/物料主档/Recipe 主档的 CRUD + 审批 |
| 配置管理 | 工艺路线配置/权限配置/参数阈值配置 |
| 报表与查询 | 良率报表/产出报表/履历查询（基于已落库数据） |
| 审批表单 | ECN 审批/Recipe 变更审批/异常处置审批 |
| 基础台账 | 工装夹具台账/校准记录/维护工单 |

**共同特征**：Java/Vue2 技术栈 + 绿地新增 + 表单/列表/报表形态 + 逻辑以 CRUD + 审批 + 校验为主。

## 不适用边界（dev-flow 不该碰的）

以下场景领域复杂度远超 dev-flow 通用流程承载能力，**不要用 dev-flow 做**：

| 不适用场景 | 原因 | 正确做法 |
|-----------|------|---------|
| EAP 设备联机核心（SECS/GEM 实时通信） | 实时性/协议复杂度/可靠性要求极高 | 专项开发 + 用 `patterns/semicon/secs-gem.md` 作方法论参考 |
| SPC 实时计算引擎 | 判异算法/性能/可靠性专项 | 专项开发 + 参考 `patterns/semicon/spc-control-chart.md` |
| 追溯核心链（die↔wafer↔lot 全链路） | 数据模型/性能/合规深度 | 专项设计 + 参考 `patterns/semicon/traceability-model.md` |
| 系统集成改造（对接 ERP/WMS/SAP） | 接口契约/数据迁移/灰度专项 | 见 `references/integration.md` 方法论，不走 13 phase |
| 实时大数据（千万级 die 测试数据流式处理） | 性能/架构专项 | 专项 + 参考 `patterns/semicon/stdf-parser.md` |

> 判断原则：**逻辑主体是"业务规则 + CRUD + 审批"→ 适用；逻辑主体是"实时/协议/算法/海量数据"→ 不适用**。

## 强制 preset

封测项目使用 dev-flow 时：

- **只用 `standard`**（4-15 文件，1-2 模块）
- **禁用 `full`**（full 的 Iron Law 无人值守不适用于强领域任务，领域决策需人工介入）
- quick 仅限纯 CRUD 小改

## Iron Law 例外条款

通用 full preset 的 Iron Law（无人值守）对封测**不适用**。涉以下内容的任务，强制每阶段边界回交互模式（每个 phase 结束暂停等用户确认）：

- 工艺参数变更（影响产品良率/质量）
- 工序路由变更（影响生产流程）
- 合规规则变更（审计/追溯/电子签名）
- Recipe/ECN 变更（影响在制 Lot）

> 即使 `config.complexity_factors` 触发 full 档位，也应在 Phase 01 明确"启用交互模式例外"，覆盖 Iron Law。

## 6 步落地路径（从 0 启用封测能力）

1. **划定边界**：用本指南"适用/不适用边界"明确本次任务范围，超出边界的部分拆到专项
2. **补领域 rules**：把 `references/governance/*.md` fallback 复制到 `.claude/rules/` 并按封测语义定制（如 `e2e-real-data-validation.md` 的角色矩阵改为 pe/ee/qe/operator）
3. **插 PE/QE 评审**：standard 的 4 专家评审（架构/产品/后端/DB）外，封测任务在 Phase 02 额外插入工艺工程师(PE)/质量工程师(QE)人工评审（dev-flow 不自动派，需项目约定）
4. **另建合规层**：封测合规（ALCOA+/电子签名/审计）用 `patterns/semicon/data-integrity.md` 作骨架，在项目内单独建合规模块
5. **config 模板化**：复制 `.dev-flow.config.example.md`，启用 `patterns_enabled: [semicon/*]` + 填 `complexity_factors` + `test_accounts`（封测域账号）
6. **领域知识库分离**：工艺/设备/客户规范等领域知识不入 `learnings.md`（工程踩坑），放独立知识库（Wiki/Confluence），见 `references/learning-pipeline.md` 分离原则

## ROI 说明（务实预期）

| 场景类型 | dev-flow 预期收益 | 说明 |
|---------|------------------|------|
| 窄场景单模块（主数据/配置/报表） | **20-40% 提升** | 流程/质量门/防幻觉直接受益 |
| 端到端 MES/CIM | **有限** | 核心链 dev-flow 不适用，只能覆盖外围模块 |
| 系统集成改造 | **不适用** | 走 `references/integration.md` |

> 务实建议：把 dev-flow 用在封测项目的"外围 Web 模块"，核心实时/追溯/集成走专项。不要期望 dev-flow 包打整个封测 IT。

## 相关

- 封测 patterns：`patterns/semicon/*.md`（15 个，启用条件见各文件顶部）
- 合规门控：`references/auto-mode.md` G7 数据完整性（封测启用时硬门）
- 集成方法论：`references/integration.md`
- 通用治理规则：`references/governance/*.md`
