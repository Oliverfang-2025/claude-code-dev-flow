---
id: ai/gates
domain: ai
title: AI Gate Registration
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - ai/*
external_authority_required: false
---

# AI Gates（AI 功能条件门控注册）

> 由核心流程按 `config.patterns_enabled` 的 `ai` 前缀动态加载：启用 `ai/<pattern>` 或 `ai/*` 且 `config.ai.enabled: true` 时，读取本文件追加 AI 专属检查点、route 和 redline。
> **本领域不新增核心 G1-G7 之外的编号**。AI 检查点作为领域条件门控，挂在既有安全（G5）/ 质量框架下，仅在 AI 功能启用时生效；通用项目不启用 `ai/*` 时零干扰。

## 检查点注册（AI 专属，命名化）

| 检查点 | 触发条件 | 模式 | Evidence |
|--------|----------|------|----------|
| AI-Q1 幻觉控制 | 生成式输出面向用户 | hard | 引用溯源 / 外部校验 / 低置信标注；评测集幻觉率基线 |
| AI-Q2 Prompt Injection 防护 | 接受用户输入进入 LLM | hard | 输入隔离 + 消毒 + 输出审核 + Prompt 无 secret；越权用例测试通过 |
| AI-Q3 成本与配额 | 任意 LLM / 推理调用 | hard | token / GPU 配额 + 成本上限告警 + 模型路由 |
| AI-Q4 模型可替换 | 多次 / 长期调用 | soft | provider 抽象 + 配置驱动选模型 |
| AI-Q5 漂移监控 | 模型上线运行（自部署） | conditional | 输入分布 / 输出质量 / 反馈监控 + 重训触发；纯第三方 API 项目降级为成本/质量看板 |
| AI-Q6 降级 fallback | 生产环境调用 | hard | 主模型故障有备用模型 / 规则兜底，不向用户裸抛 |

任一 **hard** 检查点失败必须 `BLOCKED`；不得以"上线后补监控""先跑起来再说""模型够智能不用校验"绕过。

## Route Rules

| Phase | 追加规则 |
|-------|----------|
| Phase 01 design | 用 LLM 须论证范式必要性（见 `ai/llm-architecture.md §1`）；列出模型选型、上下文策略与成本预估 |
| Phase 02 review | 按 `config.ai.enabled` 启用 AI 专家（ai-architect / ai-application）；详见 `helpers/expert-selector.md` |
| Phase 03 test-doc | 增加 Prompt Injection 用例、降级 / fallback 用例、成本上限用例、漂移回归用例 |
| Phase 04 plan | 核实模型 API / 权重来源、推理框架版本、向量库选型真实存在 |
| Phase 07 code-review | AI 专家审查 Prompt 健壮性 / 输出校验 / 错误降级 / 注入防护 |
| Phase 10 verify | 按检查点逐项验证：幻觉抽样、注入越权测试、成本报表、降级演练 |

## Redline Tests

| Redline | 判定 |
|---------|------|
| Prompt Injection 可越权调用工具 / 窃取系统 Prompt | FAIL |
| 模型故障无降级导致生产不可用 | FAIL |
| 生成输出无校验直接落库 / 执行不可逆操作 | FAIL |
| 成本无上限可被恶意刷爆 | FAIL |
| 自部署模型无漂移监控，静默变笨未告警 | FAIL |

这些 redline 属于 P0 之上业务红线；任一失败即整体阻断，不被其他 P0 通过率稀释。

## Complexity Hints

可在项目配置中用通用 `complexity_factors.custom` 表示 AI 领域复杂度：

```yaml
complexity_factors:
  custom:
    - { id: ai_agent_loop, enabled: true, weight: 1, reason: "Agent 多步循环 + 工具编排，状态与降级复杂" }
    - { id: ai_rag_pipeline, enabled: true, weight: 1, reason: "RAG 检索 + 引用溯源 + 评估基线" }
```

核心流程只读取 `custom[].enabled` 和 `custom[].weight`，不识别 AI 专用字段名。
