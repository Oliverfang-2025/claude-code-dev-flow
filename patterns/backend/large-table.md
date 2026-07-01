---
id: backend/large-table
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - backend/large-table
external_authority_required: false
---

# Large Table Query Pattern（海量列表 + 游标分页 + 异步导出）

> 启用条件：查询结果可能超过 1 万行、列数很多、用户需要滚动浏览或导出大文件。
> 目标：首屏快、滚动稳、导出不压垮浏览器和应用服务。

## 编号步骤

1. **服务端分页**：默认 `page/size`；大偏移或实时追加数据使用游标分页（`last_id` / `created_at,id`）。
2. **稳定排序**：分页必须有唯一且稳定的排序键，禁止只按非唯一时间字段排序。
3. **投影字段**：列表只返回当前视图需要的字段；详情按需加载。
4. **聚合下推**：统计/筛选在 DB、搜索引擎或列存中完成，前端不拉全量计算。
5. **异步导出**：超过阈值时提交导出任务，后台生成 CSV/Excel，用户下载结果文件。
6. **查询保护**：最大 page size、最大时间范围、必填过滤条件、超时取消。
7. **可观测**：记录查询条件摘要、耗时、返回行数、导出任务状态。

## 游标分页约定

```sql
SELECT *
FROM measurement
WHERE (:last_id IS NULL OR id > :last_id)
ORDER BY id ASC
LIMIT :size;
```

若排序字段不是单调 ID，使用复合游标：

```sql
WHERE (created_at, id) > (:last_created_at, :last_id)
ORDER BY created_at, id
LIMIT :size;
```

## 验收门

| 检查项 | 通过标准 |
|--------|----------|
| 首屏性能 | 默认查询只取一页 |
| 大页保护 | page size 有上限 |
| 导出安全 | 大文件异步生成 |
| 排序稳定 | 分页排序包含唯一键 |
| 条件可控 | 无界查询会被拒绝或要求缩小范围 |

## 关联

- 前端虚拟滚动见 `patterns/frontend/virtual-scroll.md`
- 在线迁移/索引策略见 `patterns/db/online-migration.md`
