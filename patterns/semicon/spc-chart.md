---
id: semicon/spc-chart
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/spc-chart
external_authority_required: true
---

# SPC 控制图前端 Pattern

> 启用条件：`config.patterns_enabled` 含 `semicon/spc-chart` 且 `config.ui_system.visualization: echarts`。
> 适用场景：前端展示 X-bar/R 控制图 + 标注失控点（8 规则），交互钻取。

## 适用场景

- 展示某参数的 X-bar/R 控制图（CL/UCL/LCL 线 + 数据点）
- 失控点高亮（红/闪烁）+ 标注命中的 Nelson 规则编号
- 点击失控点 → 展示受影响 Lot 列表 + 跳转追溯

## 编号步骤

1. **图结构**（ECharts）：CL（中心线，虚线）/UCL/LCL（控制限，虚线，红）+ 数据点折线
2. **失控点标注**：命中的点变色（红）+ markPoint 标规则号（如"R1 超限"）
3. **子组切换**：按时间/批次子组切换（dropdown 选参数 + 子组大小），前端发请求重画
4. **控制限动态**：UCL/LCL 由后端算（spc-control-chart.md 动态窗口），前端只画不计算
5. **交互钻取**：点击失控点 → 弹窗展示受影响 Lot（同时段同设备）+ 跳 lot-trace-tree.md
6. **多图联动**：X-bar 与 R 图上下联动（同横轴），hover 高亮同子组

## 伪代码（ECharts）

```javascript
const option = {
  xAxis: { type: 'category', data: subgroups.map(s => s.label) },
  yAxis: { type: 'value' },
  series: [
    { type: 'line', data: points,
      markLine: {  // CL/UCL/LCL 线
        symbol: 'none', lineStyle: { type: 'dashed' },
        data: [
          { yAxis: limits.cl, label: { formatter: 'CL' } },
          { yAxis: limits.ucl, lineStyle: { color: 'red' }, label: { formatter: 'UCL' } },
          { yAxis: limits.lcl, lineStyle: { color: 'red' }, label: { formatter: 'LCL' } },
        ]
      },
      itemStyle: { color: p => p.dataIndex in violations ? 'red' : '#409EFF' },
      markPoint: {  // 失控点标规则号
        data: violations.map(v => ({ coord: [v.idx, points[v.idx]], value: v.rule, symbolSize: 40 }))
      }
    }
  ]
};
chart.on('click', p => {
  if (p.dataIndex in violations) this.showAffectedLots(violations[p.dataIndex]);
});
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 前端算控制限 | 公式/常数表错 | 后端算（spc-control-chart.md） |
| 失控点不明显 | 同色 | 变红 + markPoint |
| 无钻取 | 只画图 | 点击失控点弹受影响 Lot |
| 子组大小固定 | 不同参数不同 n | 后端按参数返回子组 |
| X-bar/R 不联动 | 两张独立图 | 同横轴联动高亮 |

## 关联

- 数据/规则来自 spc-control-chart.md（后端）
- 受影响 Lot 钻取用 traceability-model.md 向下追溯
- 配色 config.ui_system.state_colors
