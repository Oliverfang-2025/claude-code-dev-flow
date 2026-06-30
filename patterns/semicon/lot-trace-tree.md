---
id: semicon/lot-trace-tree
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/lot-trace-tree
external_authority_required: true
---

# Lot 追溯树可视化 Pattern

> 启用条件：`config.patterns_enabled` 含 `semicon/lot-trace-tree`。
> 适用场景：可视化展示 Lot 血缘树（Split/Merge/Rework 产生的父子关系），点击节点钻取履历。

## 适用场景

- 给一个 Lot，展示其整棵血缘树（根 → 当前，含 Split 兄弟/Merge 来源）
- 节点显示 Lot ID/数量/当前状态/当前工序
- 点击节点 → 右侧面板展示该 Lot 完整履历（traceability-model.md 向上追溯结果）

## 编号步骤

1. **数据来源**：后端递归 CTE 查血缘树（见 traceability-model.md Step 4），返回节点 + 边
2. **图布局**：树状（从上到下/从左到右），用 G6/AntV/ECharts tree 布局；Split 分叉、Merge 汇聚
3. **节点信息**：每个节点显示 `LotID / qty / status / op_seq`，Rework 节点标回流标记
4. **边类型**：实线 = Split/正常流转；虚线 = Rework 回流；粗线 = Merge 汇聚
5. **交互**：点击节点 → 右侧抽屉展示该 Lot 向上追溯履历（工序/设备/Recipe/参数）；hover 高亮血缘路径
6. **大图处理**：血缘树很深时（>5 层），默认折叠远端节点，点击展开；性能优于全量渲染

## 伪代码（AntV G6）

```javascript
const graph = new G6.TreeGraph({
  container: 'trace-tree',
  modes: { default: ['drag-canvas', 'zoom-canvas', 'collapse-expand'] },
  layout: { type: 'compactBox', direction: 'LR', getId: d => d.id },
  defaultNode: { size: [160, 50], type: 'rect' },
  defaultEdge: { type: 'cubic' },
});
graph.node(node => ({
  label: `${node.lotId}\nqty:${node.qty} ${node.status}`,
  style: { fill: statusColor(node.status) },  // 染色按状态
}));
graph.edge(edge => ({
  lineDash: edge.rework ? [4,4] : undefined,  // Rework 虚线
  lineWidth: edge.merge ? 3 : 1,
}));
graph.on('node:click', e => {
  this.showDrawer(e.item.getModel().lotId);  // 钻取履历
});
graph.read(treeData);  // 后端返回的 { nodes, edges }
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 树太深卡顿 | 全量展开 | 默认折叠 + 按需展开 |
| Merge 画成树不直观 | 树布局不能表达汇聚 | 用 DAG 布局（G6 dagre） |
| 边类型不分 | 全实线 | Rework 虚线/Merge 粗线 |
| 节点信息少 | 只 LotID | qty/status/op_seq 都标 |

## 关联

- 血缘数据来自 traceability-model.md（递归 CTE）
- 状态染色 config.ui_system.state_colors
- 点击钻取用 traceability-model.md 向上追溯 SQL
