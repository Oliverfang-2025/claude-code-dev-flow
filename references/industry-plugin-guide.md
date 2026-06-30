# Industry Plugin Guide（行业扩展包规范）

> 适用对象：需要为医疗、金融、制造、能源、政务等强领域项目扩展 dev-flow 的团队。
> 目标：新增行业能力时不改通用核心文件；行业知识通过 `patterns/<industry>/`、`config.patterns_enabled` 和条件 gate 显式启用。

## 1. 边界原则

行业扩展包只放“行业语义”和“行业证据要求”，不要复制通用工程能力。

| 放在行业包 | 下沉到通用 pattern |
|------------|-------------------|
| 行业状态机、行业对象血缘、合规留档、专业协议、行业指标口径 | 幂等、事务、消息、缓存、在线迁移、审计字段、软删除、前端性能、API 契约 |

行业规则涉及法规、客户规范、设备协议或专业算法时，必须引用外部权威源；禁止把未经验证的领域知识写进 dev-flow 通用核心。

## 2. 目录骨架

```text
patterns/<industry>/
├── gates.md                  # 本行业新增 gate / route 规则
├── <domain-pattern>.md        # 行业方法论或领域数据 pattern
└── README.md                 # 可选：本行业包索引

references/industry-<industry>.md
```

示例：

```text
patterns/medical/
├── gates.md
├── patient-consent.md
├── audit-retention.md
└── clinical-order-state.md

references/industry-medical.md
```

## 3. Pattern frontmatter

每个行业 pattern 顶部必须保留可机器读取的边界信息。推荐格式：

```yaml
---
id: medical/patient-consent
domain: medical
title: Patient Consent Pattern
classification: methodology      # methodology | domain-data | compliance
scope: industry-only             # industry-only | generic-candidate
enabled_when:
  patterns_enabled:
    - medical/patient-consent
external_authority_required: true
gates:
  - G7
---
```

字段含义：

| 字段 | 要求 |
|------|------|
| `id` | 必须等于 `config.patterns_enabled` 中的命名空间路径 |
| `domain` | 行业短名，例如 `semicon`、`medical`、`finance` |
| `classification` | `methodology` 表示方法论，`domain-data` 表示领域数据/口径，`compliance` 表示合规规则 |
| `scope` | 只有 `generic-candidate` 才能申请下沉到通用 pattern |
| `enabled_when` | 明确启用条件，不能依赖隐式行业判断 |
| `external_authority_required` | 涉法规、协议、工艺、客户规范时为 `true` |
| `gates` | 本 pattern 影响的 gate，例如 G7 数据完整性 |

## 4. `patterns_enabled` 命名空间

行业扩展必须使用 `<industry>/<pattern>` 命名，不占用通用目录：

```yaml
patterns_enabled:
  - backend/idempotency
  - db/schema-evolution
  - medical/patient-consent
  - medical/audit-retention
```

规则：

1. 不要把行业 pattern 默认加入通用模板；项目必须显式启用。
2. 支持 `<industry>/*` 批量启用，但发布前应展开成具体列表，便于审计。
3. 行业 pattern 内引用通用能力时只链接通用文件，不复制内容。
4. 命名空间不可复用通用名称，例如不要写 `backend/medical-audit`。

## 5. 条件 gate 挂载

每个行业目录提供 `patterns/<industry>/gates.md`，声明本行业追加的 gate、触发条件和 evidence。

推荐结构：

```markdown
# <Industry> Gates

## Gate Registration

| Gate | Trigger | Mode | Evidence |
|------|---------|------|----------|
| G7 | `config.patterns_enabled` contains `medical/*` | hard | consent audit, retention proof, access log |

## Route Rules

- Phase 01：涉及法规/专业协议时必须列外部权威源。
- Phase 02：追加行业专家人工评审。
- Phase 08b：按本文件 G7 evidence 判定是否 BLOCKED。
```

gate 设计要求：

| 项 | 要求 |
|----|------|
| Trigger | 只基于 `config.patterns_enabled`、stack 或明确配置，不硬编码行业名到核心流程 |
| Mode | 写清 hard / soft；hard 失败必须 BLOCKED |
| Evidence | 必须是可复查产物：SQL、日志、截图、报告、审批记录或外部文档引用 |
| Fallback | 通用项目未启用时零影响 |

## 6. 行业参考文档

每个行业建议新增 `references/industry-<industry>.md`，说明：

1. dev-flow 能覆盖的低风险模块。
2. 不适合 dev-flow 承担的核心领域能力。
3. 本行业 gate 与 evidence。
4. pattern 覆盖表。
5. 外部权威源要求。
6. 启用配置示例。

## 7. Semicon reference 实现

当前参考实现是半导体封测 OSAT：

| 规范项 | semicon 对应实现 |
|--------|------------------|
| 行业目录 | `patterns/semicon/` |
| 启用命名 | `semicon/*` 或 `semicon/<pattern>` |
| 行业边界文档 | `references/industry-osat.md` |
| 条件 gate | G7 数据完整性，见 `patterns/semicon/gates.md` 与 `patterns/semicon/data-integrity.md` |
| 通用能力下沉 | 消息、幂等、事务、在线迁移、审计字段、软删除、大表查询已放入通用 pattern |
| 行业保留内容 | SECS/GEM、STDF、Lot 状态机、Recipe 版本、SPC、追溯、工位终端、良率看板 |

新增医疗或金融行业包时，先复制 semicon 的边界分层方式：行业包写专业语义，通用工程能力回链 `patterns/backend/`、`patterns/db/`、`patterns/frontend/`。

## 8. 新行业接入 Checklist

- [ ] 新建 `references/industry-<industry>.md`，写明适用/不适用边界。
- [ ] 新建 `patterns/<industry>/gates.md`，声明本行业条件 gate。
- [ ] 每个行业 pattern 都有 frontmatter，且 `id` 与 `patterns_enabled` 一致。
- [ ] `classification` 区分方法论、领域数据、合规规则。
- [ ] 涉专业结论的 pattern 标注 `external_authority_required: true`。
- [ ] `.dev-flow.config.example.md` 只给注释示例，不默认启用行业包。
- [ ] 通用能力已回链通用 pattern，未在行业包重复维护。
- [ ] README 或行业边界文档能让新人按模板创建第二个行业包。
