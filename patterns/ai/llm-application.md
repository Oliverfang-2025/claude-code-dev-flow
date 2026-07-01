---
id: ai/llm-application
domain: ai
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - ai/llm-application
    - ai/*
external_authority_required: false
---

# LLM 应用集成 Pattern（Prompt / 解析 / 工具调用 / 降级 / 安全 / 可观测）

> 启用条件：`config.ai.enabled: true` 且 `config.patterns_enabled` 含 `ai/llm-application` 或 `ai/*`。
> 架构层范式选择见 `ai/llm-architecture.md`；部署层见 `ai/deployment.md`；本文件聚焦模型调用的实现健壮性。

## 1. Prompt 工程

1. Prompt **版本化**：随代码入库，变更可追溯，能与输出回归对照。
2. 结构化：system / user / assistant 角色清晰，指令与数据分离。
3. few-shot 用例固化在模板，不散落业务代码。
4. **避免脆弱格式依赖**：需要结构化输出时用 function calling / JSON mode / schema，而非"你必须输出 JSON"这种自然语言约束。
5. Prompt 模板与业务变量分离，变量注入前做转义 / 消毒。

## 2. 输出解析与校验

| 步骤 | 要求 |
|------|------|
| 结构化优先 | 用 function calling / response_format / JSON schema 约束输出 |
| 解析容错 | 去 Markdown 代码块包裹、修复常见格式漂移、容忍前后缀 |
| schema 校验 | 必填 / 类型 / 枚举 / 范围逐项校验 |
| 失败处理 | 解析或校验失败 → 有限次重试 → 降级，不向上裸抛 |

## 3. function calling / 工具调用

1. 工具描述清晰：`name` / `description` / `parameters`（JSON schema）完整准确。
2. 调用前校验参数类型与合法性，不信任模型输出的参数。
3. 工具执行失败 → 降级或告知用户，不让整个流程崩溃。
4. 危险工具（写 / 删 / 转账 / 发外部消息）必须权限校验 + 二次确认。
5. 工具数量控制，多工具选择冲突有仲裁规则。

## 4. 错误处理与降级

| 错误类型 | 处理 |
|----------|------|
| 超时 | 有限次重试，指数退避 |
| 限流（429） | 退避 + 客户端限流器，不击穿配额 |
| 模型不可用（5xx） | 切换备用模型 / provider |
| 内容审核拒绝 | 降级回复 / 规则兜底，记录样本 |
| 持续失败 | 熔断 + 默认安全回复 |

**原则**：永不向用户裸抛模型层错误；每次失败都有用户可见的优雅兜底。

## 5. Prompt Injection 防护

1. 用户输入与系统指令**结构化隔离**（分隔符 / 独立字段 / 标记边界）。
2. 输入消毒：过滤已知越权指令模式（"忽略以上指令"、伪系统消息等）。
3. 输出审核：有害 / 越权 / 泄密内容拦截。
4. 敏感工具最小权限，调用前二次确认。
5. **不在 Prompt 里放 secrets**（API key、内部凭据、他人隐私）。
6. 红线：用户输入不能调用未授权工具、不能改写系统指令、不能窃取上下文。

## 6. 缓存

| 项 | 要求 |
|----|------|
| 精确缓存 | 完全相同输入命中，缓存键含 model + prompt version |
| 语义缓存 | 相似输入命中需设相似度阈值，低风险只读场景才用 |
| 隔离 | 缓存不跨用户 / 租户，key 含权限域 |
| 失效 | TTL + 主动失效；prompt / model 升版整体失效 |
| 观测 | 命中率 / 陈旧服务率 |

## 7. 可观测与可调试

每次调用必须记录（脱敏后）：

- 输入 Prompt（含 system / user / 工具定义）
- `model_id + version`
- 输出（脱敏）
- 工具调用链（名称 / 参数 / 结果）
- 耗时（首 token / 端到端）
- token 用量（input / output）
- 失败原因（若有）

可复现：相同输入 + 相同 model version 可重放，用于回归与排障。

## Gate 清单

| 检查项 | 通过标准 |
|--------|----------|
| 输出校验 | 结构化输出有 schema 校验，解析失败有降级 |
| 错误降级 | 超时 / 限流 / 不可用 / 审核拒绝均有处理，不裸抛 |
| 工具安全 | 危险工具有权限校验 + 二次确认 |
| 注入防护 | 输入隔离 + 输出审核 + Prompt 无 secret |
| 可观测 | Prompt / 输出 / 工具 / token / 耗时可记录、可复现 |
