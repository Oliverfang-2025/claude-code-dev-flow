# 可观测性规范

可观测性设计必须让线上问题能按 `traceId -> 日志 -> 指标 -> 健康检查 -> 告警` 串起来定位。设计阶段在 `prompts/design-template.md §12.5` 填写；代码审查阶段按 `verifiers/quality-gate.md` 检查。

## 结构化日志

日志必须使用结构化字段，不依赖自然语言拼接来承载关键上下文。

建议字段：

| 字段 | 要求 |
|------|------|
| `traceId` | 每条入口链路、异步任务、MQ 消费日志都必须有 |
| `spanId` | 有链路追踪能力时记录；没有时可省略 |
| `userId` / `tenantId` | 涉及登录态、租户、客户隔离时记录；避免记录手机号、身份证、token |
| `operation` | 业务动作名称，如 `order.approve`、`lot.hold` |
| `bizId` | 订单号、批次号、单据号等业务定位键 |
| `result` | `success` / `failure` / `skipped` |
| `durationMs` | 入口、外部调用、批处理步骤耗时 |
| `errorCode` | 业务异常或系统异常码 |

异常日志必须把原始异常对象传给日志框架，保留堆栈。禁止只记录 `e.getMessage()` 后返回空值、默认值或继续成功流程。

## traceId 与 MDC

入口规则：

1. 优先读取 W3C `traceparent`。
2. 没有 `traceparent` 时读取 `X-Trace-Id`。
3. 两者都没有时生成新的 `traceId`。
4. 在请求上下文中注入 MDC / ThreadContext / AsyncLocalStorage / contextvars 等同类机制。
5. 请求结束、任务结束、线程复用前必须清理上下文。

异步规则：

- 线程池、Promise、协程、消息队列消费必须显式传递 trace 上下文。
- 消息体或 header 中至少携带 `traceId`；有标准追踪设施时携带 `traceparent`。
- 重试、死信、补偿日志复用同一 `traceId`，并增加 `attempt` / `retryCount` 字段。

## HTTP header 透传

出站 HTTP / gRPC / Webhook 调用必须透传链路上下文：

| Header | 用途 |
|--------|------|
| `traceparent` | 首选，符合 W3C Trace Context |
| `X-Trace-Id` | 兼容旧系统或无标准追踪库的服务 |
| `X-Request-Id` | 可选；若项目已有约定，可与 `traceId` 统一映射 |

收到第三方回调时，如果对方未传 trace header，本系统生成新 `traceId`，并记录第三方请求 ID 作为 `externalRequestId`。

## 指标命名

指标必须稳定、低基数、可聚合。

命名建议：

| 类型 | 命名示例 | 标签 |
|------|----------|------|
| 请求计数 | `http_server_requests_total` | `method`、`route`、`status` |
| 请求耗时 | `http_server_request_duration_seconds` | `method`、`route` |
| 外部调用 | `external_client_request_duration_seconds` | `target`、`operation`、`status` |
| 队列积压 | `queue_backlog_messages` | `queue` |
| 业务动作 | `business_operation_total` | `operation`、`result` |

禁止把用户 ID、订单号、完整 URL、异常消息、SQL 文本作为指标 label。

## 健康检查分级

| 检查 | 用途 | 返回内容 |
|------|------|----------|
| liveness | 进程是否存活；失败可重启 | 只检查本进程主循环 |
| readiness | 是否可接流量 | DB / 缓存 / MQ 等关键依赖的最小探测结果 |
| dependency | 依赖细分诊断 | 依赖名、状态、耗时、失败原因摘要 |

健康检查不得泄露密码、token、连接串。依赖失败要可定位，但错误信息必须脱敏。

## 告警通道

设计阶段至少明确以下内容：

| 告警项 | 示例 |
|--------|------|
| 触发条件 | 5 分钟错误率 > 2%；队列积压 > 10000；readiness 连续失败 |
| 严重级别 | P0 / P1 / P2 |
| 通知通道 | PagerDuty、飞书、Slack、邮件、短信、值班群 |
| 责任人 | 服务 owner 或值班角色 |
| 首要排查入口 | dashboard 链接、日志查询模板、runbook |

告警必须有降噪策略，例如持续窗口、重复抑制、恢复通知和维护窗口。
