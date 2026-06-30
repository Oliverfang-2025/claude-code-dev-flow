---
id: backend/api-contract
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - backend/api-contract
external_authority_required: false
---

# API Contract Pattern（版本 / 兼容 / 错误码 / 分页 / OpenAPI）

> 启用条件：新增或修改 HTTP/RPC API、前后端 DTO、开放接口、Webhook、异步任务查询接口或第三方集成接口。
> 目标：让接口契约可生成、可评审、可回归，避免字段删除、类型漂移、错误码不一致导致客户端断裂。

## 1. 版本化

| 方式 | 适用 | 要求 |
|------|------|------|
| URL 版本 `/api/v1/...` | 对外 API、移动端、第三方集成 | 破坏性变更升大版本；旧版本有废弃时间 |
| Header / Media Type | 内部服务或网关统一版本 | 文档必须写清默认版本和兼容窗口 |
| 事件 schema version | MQ、Webhook、Outbox | payload 含 `schema_version`；破坏性变更新事件类型 |

废弃接口必须至少给出：替代接口、停止新增使用日期、下线日期、影响客户端和迁移说明。

## 2. 兼容性规则

| 变更 | 兼容性 | 处理方式 |
|------|--------|----------|
| 新增可选响应字段 | 兼容 | 允许；客户端不得依赖字段顺序 |
| 新增必填请求字段 | 不兼容 | 新版本或提供默认值/灰度兼容 |
| 删除/重命名字段 | 不兼容 | 保留旧字段并标 deprecated，迁移后再删 |
| 字段类型变更 | 不兼容 | 新字段名或新版本 |
| 枚举新增值 | 条件兼容 | 客户端必须有 unknown fallback；否则新版本 |
| 错误码语义变更 | 不兼容 | 新错误码，旧码保留原语义 |

DTO 禁止直接暴露 ORM Entity；金额、时间、枚举、布尔、空值语义必须在契约中写明。

## 3. 统一响应与错误码

推荐响应包含：

```json
{
  "code": "ORDER_CONFLICT",
  "message": "订单状态已变更",
  "data": {},
  "traceId": "9f4c...",
  "details": []
}
```

| 项 | 要求 |
|----|------|
| `code` | 稳定机器可读，不复用旧语义 |
| `message` | 面向用户或调用方；内部细节进日志 |
| `traceId` | 每个错误响应可关联日志 |
| `details` | 参数校验错误可返回字段级信息 |
| HTTP status | 与业务 code 区分；不要全部返回 200 |

错误码必须覆盖：参数校验、未认证、无权限、资源不存在、状态冲突、幂等冲突、限流、下游不可用、系统错误。

## 4. 分页、排序与过滤

| 项 | 要求 |
|----|------|
| 默认分页 | `page/size` 或 cursor 二选一；默认 size 和最大 size 写入契约 |
| 稳定排序 | 排序字段必须白名单；同值时追加唯一键 |
| 大偏移 | 大表或实时追加数据优先 cursor；见 `patterns/backend/large-table.md` |
| 总数 | 说明是否返回 `total`；大表允许异步或近似总数 |
| 过滤 | 枚举、日期范围、租户/权限过滤语义明确 |

## 5. OpenAPI 产出

每个 API 变更必须同步产出或更新 OpenAPI / Swagger：

1. path、method、summary、tags 与设计文档一致。
2. request/response schema 使用 DTO，不使用 `Map<String,Object>` 逃避契约。
3. required、nullable、format、enum、min/max、example 完整。
4. 错误响应列出通用错误码和本接口业务错误码。
5. 生成物纳入评审或 CI 差异检查；破坏性 diff 必须有版本化方案。

## Gate 清单

| 检查项 | 通过标准 |
|--------|----------|
| 版本 | 对外/长期客户端 API 有版本和废弃策略 |
| 兼容 | 无未说明的字段删除、重命名、类型变更、必填变更 |
| 错误 | 统一错误 envelope、HTTP status、业务 code 和 traceId 一致 |
| 分页 | 默认/最大 size、排序白名单、cursor/offset 选择明确 |
| OpenAPI | schema 与 DTO 同步，错误响应和 examples 完整 |
| 幂等 | 写接口和可重试接口标注幂等键或不可重试原因 |
| 韧性 | 高风险接口标注限流、超时、降级或熔断策略 |
