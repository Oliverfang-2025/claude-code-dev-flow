---
id: frontend/virtual-scroll
domain: core
classification: methodology
scope: generic
knowledge_boundary: methodology
enabled_when:
  patterns_enabled:
    - frontend/virtual-scroll
external_authority_required: false
---

# Virtual Scroll Pattern（大列表虚拟滚动 + 动态列）

> 启用条件：前端列表可能渲染超过 1000 行、列很多、滚动卡顿或需要冻结列。
> 目标：DOM 只渲染可见区域，数据按页/游标加载，用户滚动流畅。

## 编号步骤

1. **选用成熟组件**：优先使用 vxe-table、ag-grid、TanStack Virtual、Element Plus Virtualized Table 等库。
2. **固定行高**：虚拟滚动必须有稳定 row height；可变高度需要测量缓存。
3. **服务端加载**：前端不一次性拉全量；滚动接近底部加载下一页或下一游标。
4. **冻结关键列**：ID、名称、状态、操作列固定；宽表参数列横向滚动。
5. **动态列协议**：后端返回 `columns` 元数据，前端按类型/宽度/格式渲染。
6. **状态染色**：通过 className/formatter 处理状态色，不在模板里堆大量条件。
7. **导出分流**：大数据导出走后端异步任务，前端只展示进度和下载链接。

## 数据协议

```json
{
  "columns": [
    { "field": "id", "title": "ID", "width": 120, "fixed": "left" },
    { "field": "status", "title": "Status", "type": "tag" }
  ],
  "rows": [],
  "next_cursor": "opaque-cursor",
  "has_more": true
}
```

## 验收门

| 检查项 | 通过标准 |
|--------|----------|
| DOM 稳定 | 渲染节点数量随可见行数变化，不随总行数线性增长 |
| 滚动流畅 | 快速滚动无明显白屏/卡顿 |
| 数据增量 | 首屏只加载一页 |
| 列可配置 | 动态列不需要改前端代码 |
| 导出安全 | 大导出不在浏览器拼文件 |

## 关联

- 后端分页/导出见 `patterns/backend/large-table.md`
