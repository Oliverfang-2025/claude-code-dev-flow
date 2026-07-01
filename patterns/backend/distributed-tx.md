---
id: backend/distributed-tx
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - backend/distributed-tx
external_authority_required: false
---

# Distributed Transaction Pattern（Saga + 补偿 + 恢复）

> 启用条件：一个业务流程跨服务、跨数据库、跨外部系统，无法使用单个本地事务保证一致性。
> 目标：把长流程拆成可恢复的小事务，失败时按业务补偿回到可解释状态。

## 适用场景

- 下单后扣库存、扣款、开票、通知物流
- 审批通过后同步多个外部系统
- 跨服务资源预占/释放
- 需要人工介入的长流程

## 编号步骤

1. **短事务优先**：能用单库事务解决时不要引入 Saga。
2. **流程建模**：每个 step 定义 `do`、`compensate`、幂等键、超时、重试次数。
3. **状态持久化**：`saga_instance` 记录当前 step、状态、补偿进度、错误摘要。
4. **正向执行**：每步成功后落库，再进入下一步；崩溃后从最后成功点恢复。
5. **反向补偿**：任一步失败时按相反顺序执行已成功 step 的补偿。
6. **补偿失败处理**：进入 `compensation_failed`，告警 + 人工处理；禁止吞异常伪装成功。
7. **外部调用幂等**：每次外部调用带全局 request id，重试不能重复扣减/创建。

## 参考状态

| 状态 | 含义 | 下一步 |
|------|------|--------|
| running | 正向执行中 | 继续 step |
| completed | 全部成功 | 结束 |
| compensating | 反向补偿中 | 继续补偿 |
| compensation_failed | 补偿失败 | 人工/重试 |
| cancelled | 已取消且补偿完成 | 结束 |

## 验收门

| 检查项 | 通过标准 |
|--------|----------|
| 可恢复 | saga_instance 可从任意 step 恢复 |
| 补偿明确 | 每个已执行 step 有补偿策略或明确不可补偿风险 |
| 幂等 | 正向和补偿动作都可重试 |
| 告警 | 正向失败、补偿失败、超时均有可见告警 |
| 边界清晰 | 文档说明哪些一致性是最终一致 |

## 关键陷阱

| 陷阱 | 后果 | 修复 |
|------|------|------|
| 把 Saga 当 ACID | 用户看到中间态 | 明确状态机和查询口径 |
| 补偿不可执行 | 半完成状态无人处理 | 设计补偿或人工 playbook |
| 长事务包外部调用 | 锁等待/死锁 | 本地小事务 + Saga |
| 重试无幂等 | 副作用放大 | 请求 ID + 幂等表 |
