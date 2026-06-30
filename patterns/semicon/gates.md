---
id: semicon/gates
domain: semicon
title: Semicon Gate Registration
classification: compliance
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/*
external_authority_required: true
gates:
  - G7
---

# Semicon Gates（OSAT 条件门控注册）

> 由核心流程按 `config.patterns_enabled` 的 domain 前缀动态加载：启用 `semicon/<pattern>` 或 `semicon/*` 时，读取本文件追加 gate、route 和 evidence 要求。

## Gate Registration

| Gate | Trigger | Mode | Evidence |
|------|---------|------|----------|
| G7 数据完整性 | `config.patterns_enabled` 含 `semicon/*` 或任一 `semicon/<pattern>` | hard | 审计日志、追溯链、链式哈希、回滚/对账证据 |

## G7 Checkpoints

| 检查点 | 要求 | Evidence |
|--------|------|----------|
| G7-a 审计覆盖 | 状态变更、关键参数变更、Recipe/ECN 审批必须写审计日志 | 审计表查询、traceId、操作人/时间/前后值 |
| G7-b 追溯链 | 任一 die / wafer / Lot 可向上追溯到工序、设备、Recipe、操作员、SPC 状态 | 查询截图或 API 响应 |
| G7-c 不可篡改 | 合规审计日志链式哈希未断裂 | hash 校验脚本输出 |
| G7-d 回滚对账 | 破坏性 DDL、批量回填、状态迁移有 down.sql 或前滚修复策略 | migration、对账 SQL、回滚说明 |

G7 任一 hard checkpoint 失败时必须 BLOCKED；不得以“上线后补数据”或“后续修脚本”绕过。

## Route Rules

| Phase | 追加规则 |
|-------|----------|
| Phase 01 design | 涉工艺参数、工序路由、设备协议、SPC、ALCOA+ 时必须列外部权威源 |
| Phase 02 review | 标准专家外，项目应追加 PE/QE 或合规人工评审 |
| Phase 03 test-doc | CHAIN 增加反向追溯链、Split/Merge 数量守恒链、审计动线链 |
| Phase 04 plan | 核实设计文档引用的设备手册、客户规范、协议标准真实存在且章节准确 |
| Phase 08b verify | 状态变更审计、追溯链、链式哈希按 G7 evidence 逐项验证 |

## Redline Tests

| Redline | 判定 |
|---------|------|
| 追溯完整性断裂 | FAIL |
| Lot 状态机非法转移 | FAIL |
| Split/Merge 数量不守恒 | FAIL |
| 审计日志缺失或 hash 链断裂 | FAIL |

这些 redline 用例属于 P0 之上业务红线；任一失败即整体阻断，不被其他 P0 通过率稀释。

## Complexity Hints

可在项目配置中用通用 `complexity_factors.custom` 表示领域复杂度：

```yaml
complexity_factors:
  custom:
    - { id: semicon_state_machine, enabled: true, weight: 1, reason: "Lot Split/Merge/Rework 状态机" }
    - { id: semicon_traceability, enabled: true, weight: 1, reason: "die/wafer/Lot 追溯链" }
```

核心流程只读取 `custom[].enabled` 和 `custom[].weight`，不识别行业专用字段名。
