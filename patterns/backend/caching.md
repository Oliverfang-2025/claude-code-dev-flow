---
id: backend/caching
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - backend/caching
external_authority_required: false
---

# Caching Pattern（穿透 / 雪崩 / 击穿 / 一致性）

> 启用条件：使用 Redis、本地缓存、CDN、查询结果缓存、字典缓存、热点对象缓存或任何跨请求缓存。目标是让缓存设计同时回答“怎么防打穿、怎么过期、怎么更新、怎么观测”。

## 1. 缓存穿透

缓存穿透指请求不存在的数据，缓存无法命中，流量持续打到 DB 或下游。

| 策略 | 适用场景 | 要求 |
|------|----------|------|
| 空值缓存 | 不存在 key 会被频繁查询 | TTL 短于正常值；区分 null 与系统错误 |
| 布隆过滤器 | key 空间大、恶意探测多 | 初始化来源明确；误判率、重建策略有记录 |
| 参数校验 | 明显非法 ID / 枚举 / 租户 | 在入口拒绝，不进入缓存层 |

禁止把下游异常当作空值长期缓存。

## 2. 缓存雪崩

缓存雪崩指大量 key 同时过期或缓存服务不可用，引发下游峰值。

| 策略 | 要求 |
|------|------|
| 随机 TTL | 在基础 TTL 上增加抖动，例如 `ttl + random(0, ttl*0.2)` |
| 分批预热 | 热点 key 分批加载，避免启动时集中打 DB |
| 熔断兜底 | Redis 不可用时限流、降级或返回陈旧值，不无限打 DB |
| 多级缓存 | 本地只缓存低风险只读数据，必须有容量和失效策略 |

## 3. 缓存击穿

缓存击穿指单个热点 key 过期瞬间，大量并发同时回源。

| 策略 | 要求 |
|------|------|
| 互斥锁 | 只有一个请求回源，其余等待、快速失败或返回旧值 |
| 逻辑过期 | 过期后先返回旧值，后台异步刷新 |
| 热点永不过期 | 只适合可接受陈旧的读多写少数据；必须有主动失效 |
| 请求合并 | 同一 key 的并发加载合并为一个 future/promise |

互斥锁必须有超时和唯一 token，释放锁时校验 token。

## 4. 缓存一致性

默认使用 Cache Aside：

```text
read:  cache get -> miss -> db read -> cache set with ttl
write: db commit -> delete cache -> optional delayed delete
```

规则：

1. 写路径先写 DB，提交成功后删缓存；不要先删缓存再写 DB 后静默失败。
2. 高并发写读竞争可用延迟双删：提交后立即删一次，短延迟后再删一次。
3. 需要强一致的读不要走缓存，或必须绑定版本号/CAS。
4. 缓存 key 必须包含租户/权限/数据域，避免跨用户串数据。
5. 缓存值要有 schema version，结构变更时可整体失效或兼容读取。

## 5. Key 与 TTL 规范

| 项 | 要求 |
|----|------|
| key 命名 | `{service}:{domain}:{id}`，多租户加 `tenant:{tenantId}` |
| TTL | 每类 key 明确基础 TTL、随机抖动、最大陈旧时间 |
| 容量 | 本地缓存必须设置 max size / weight |
| 序列化 | JSON/Proto schema 变更有版本 |
| 观测 | hit rate、miss rate、load latency、eviction、lock wait、stale served |

## Gate 清单

| 检查项 | 通过标准 |
|--------|----------|
| 穿透 | 空值缓存/布隆过滤器/入口校验至少一种，且不缓存系统异常 |
| 雪崩 | TTL 有随机抖动；缓存不可用有降级/限流 |
| 击穿 | 热点 key 有互斥锁、逻辑过期或请求合并 |
| 一致性 | 写路径遵守 DB commit 后删缓存；必要时延迟双删 |
| 隔离 | key 包含租户/权限/数据域，不跨用户复用 |
| 观测 | 有命中率、回源耗时、失败率和锁等待指标 |
