---
id: db/audit-fields
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - db/audit-fields
external_authority_required: false
---

# Audit Fields Pattern（created/updated 归属字段）

> 启用条件：业务表需要追踪创建/修改人和时间；通用项目默认启用，合规项目可叠加更强审计。
> 目标：每条业务记录可归属、可排序、可排查，且字段由框架统一注入。

## 标准字段

| 字段 | 类型建议 | 说明 |
|------|----------|------|
| created_by | VARCHAR/ BIGINT | 创建人 ID 或系统主体 |
| created_at | TIMESTAMP | 创建时间，统一时区 |
| updated_by | VARCHAR/ BIGINT | 最后修改人 |
| updated_at | TIMESTAMP | 最后修改时间 |

可选字段：
- `tenant_id`：多租户隔离
- `source_system`：外部同步来源
- `request_id`：请求链路追踪

## 编号步骤

1. **建表默认带字段**：所有业务表设计时先放入四个审计字段。
2. **框架自动注入**：MyBatis Interceptor、JPA EntityListener、ORM hook 或 DB trigger 统一填充。
3. **禁止业务散填**：业务代码不得手动传 `created_at`/`updated_at` 覆盖系统时间。
4. **时区统一**：数据库和应用约定 UTC 或项目标准时区；展示层再转换。
5. **导入数据标记来源**：批量导入使用系统用户，并记录 source/request id。
6. **更新策略明确**：只读表或事实表可只含 created 字段，但需在设计中说明。

## 验收门

| 检查项 | 通过标准 |
|--------|----------|
| 字段齐全 | 业务表含 created/updated 字段或说明豁免 |
| 自动注入 | 框架层统一填充 |
| 时区一致 | 文档写明存储时区 |
| 不可伪造 | 前端/API 不能直接写审计字段 |
| 查询可用 | 常用审计字段有必要索引 |

## 关联

- 软删字段见 `patterns/db/soft-delete.md`
- 合规级不可篡改审计见启用的 `patterns/<domain>/gates.md` 或对应 domain data-integrity pattern
