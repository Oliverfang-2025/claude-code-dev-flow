---
id: backend/concurrency
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - backend/concurrency
external_authority_required: false
---

# Concurrency Pattern（事务隔离 / 锁顺序 / 线程池 / 共享状态）

> 启用条件：状态流转、库存/余额/额度扣减、批量处理、异步任务、并发审批、定时任务、MQ 消费、线程池或缓存共享状态。目标是把并发正确性写成可检查规则，而不是依赖评审经验。

## 1. 事务隔离级别

| 场景 | 推荐策略 | 禁止做法 |
|------|----------|----------|
| 普通 CRUD | 默认 Read Committed + 唯一约束兜底 | 为了“保险”全局开 Serializable |
| 状态流转 | `WHERE id=? AND status=? AND version=?` CAS | 先查状态再无条件更新 |
| 库存/余额/额度 | 行锁 / 原子 UPDATE / 唯一约束 / 幂等键 | 应用内 `synchronized` 代替 DB 约束 |
| 跨多资源扣减 | 固定锁顺序 + 短事务 | 按用户输入顺序随机加锁 |
| 报表一致读 | 快照读或明确时间窗口 | 长事务包住全量查询和导出 |

规则：

- 隔离级别必须匹配业务不变量；不能只写“默认事务”。
- 使用乐观锁时，影响行数为 0 必须返回并发冲突或重试，不能静默成功。
- 悲观锁必须有稳定索引命中和超时策略，避免长时间阻塞。

## 2. 死锁预防：锁顺序

多资源更新必须按稳定顺序加锁：

```text
sort(resource_ids) -> lock/update in sorted order
```

示例：

```sql
SELECT *
FROM account
WHERE id IN (:from_id, :to_id)
ORDER BY id
FOR UPDATE;
```

验收：

- 同一业务动作中所有调用方使用相同锁顺序。
- 批量更新按主键或业务唯一键排序。
- 死锁重试最多有限次数，并记录 traceId、资源 ID、重试次数。

## 3. 线程池规则

Java 后端禁止直接使用：

```java
Executors.newFixedThreadPool(...)
Executors.newCachedThreadPool()
Executors.newSingleThreadExecutor()
Executors.newScheduledThreadPool(...)
```

必须显式配置：

| 参数 | 要求 |
|------|------|
| corePoolSize / maxPoolSize | 与 CPU/IO 类型和下游容量匹配 |
| queueCapacity | 有上限，禁止无界队列 |
| keepAliveSeconds | 与任务类型匹配 |
| rejectedExecutionHandler | 明确拒绝、降级或 CallerRuns 策略 |
| threadNamePrefix | 可定位模块和任务 |
| metrics | 暴露 active、queue、completed、rejected |

异步任务必须传递 trace 上下文；见 `references/observability.md`。

## 4. 共享可变状态

禁止在单例 Service / Controller 中保存请求级可变状态：

```java
private List<Long> currentIds;
private Map<String, Object> tempCache = new HashMap<>();
private SimpleDateFormat formatter = new SimpleDateFormat("yyyy-MM-dd");
```

替代：

- 请求级变量放在方法局部变量或请求上下文中。
- 共享缓存使用线程安全容器并设置容量、TTL、失效策略。
- 时间格式化使用不可变线程安全类型，例如 `DateTimeFormatter`。
- static mutable 集合必须有并发访问说明和测试。

## 5. `@Transactional` 内禁止远程调用

事务内禁止：

- HTTP / RPC / gRPC 调用
- MQ 发送或等待回执
- 文件上传/下载
- 用户交互等待
- 大对象生成、报表导出、第三方回调

推荐顺序：

1. 短事务写本地状态。
2. 提交后发送事件或写 Outbox。
3. 下游异步消费，失败可重试/补偿。

## Gate 清单

| 检查项 | 通过标准 |
|--------|----------|
| 隔离级别 | 业务不变量对应 Read Committed / 行锁 / Serializable / CAS 之一 |
| 锁顺序 | 多资源更新按稳定顺序加锁 |
| 线程池 | 无 `Executors.newXxx`；线程池有队列上限、拒绝策略、名称和指标 |
| 共享状态 | 单例 Bean 无请求级 mutable 字段；static mutable 有并发保护 |
| 事务边界 | `@Transactional` 内无远程调用、MQ 等待、文件 IO、用户等待 |
| 冲突处理 | CAS 影响 0 行、死锁、超时都有明确返回或有限重试 |
