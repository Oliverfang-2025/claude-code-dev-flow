---
id: semicon/data-integrity
domain: semicon
classification: compliance
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/data-integrity
external_authority_required: true
---

# 封测数据完整性 Pattern（ALCOA+ + 电子签名 + 留档）

> 启用条件：`config.patterns_enabled` 含 `semicon/data-integrity`。
> 通用审计字段和软删见 `patterns/db/audit-fields.md`、`patterns/db/soft-delete.md`；本文件保留封测合规强化规则。
> 这是 G7 数据完整性硬门的行业规则真源。

## ALCOA+ 行业落地

| 原则 | 封测落地 |
|------|----------|
| Attributable | 操作员、设备、Recipe、Lot/wafer/die 全部可归属 |
| Legible | Bin、Recipe、SPC 规则使用业务可读编码 |
| Contemporaneous | 设备事件时间和 host 接收时间都保留 |
| Original | STDF、SECS/GEM 原始报文或 hash 可追溯 |
| Accurate | Recipe/SPC/客户隔离用约束和审核防错 |
| Complete | Scrap/Hold/Release/Recipe approve 不物理删除 |
| Consistent | 统一时区，跨设备时钟漂移要记录 |
| Enduring | 按客户/法规留档期归档只读 |
| Available | 审计期可按 Lot/Recipe/设备快速追溯 |

## 行业强化项

1. **电子签名**：Recipe 批准、Lot Scrap、客户放行等关键动作必须记录签名意图、签名人、复核人、时间和原因；双签不得同人。
2. **链式审计**：关键参数变更审计记录 `prev_hash`/`record_hash`，定时校验断链。
3. **原始数据保留**：STDF 原始文件、SECS/GEM 原始消息或其不可抵赖 hash 必须可回查。
4. **客户隔离审计**：跨客户数据访问必须记录访问人、客户范围和用途。
5. **留档归档**：到期归档为只读，不直接物理删除生产历史。

## G7 检查点

| 检查项 | 通过标准 |
|--------|----------|
| 关键动作签名 | 双签/意图/原因齐全 |
| 原始数据可追溯 | 加工数据能回到 STDF/设备原始来源 |
| 审计不可篡改 | 链式 hash 或等价机制可校验 |
| 留档策略 | 客户/法规留档期明确 |
| 客户隔离 | 审计维度含 customer/site |

## 关联

- 通用审计字段：`patterns/db/audit-fields.md`
- 通用软删：`patterns/db/soft-delete.md`
- review-audit 第 11 维度：`prompts/review-audit.md`
