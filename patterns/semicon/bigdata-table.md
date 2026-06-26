# 海量测试数据表格 Pattern

> 启用条件：`config.patterns_enabled` 含 `semicon/bigdata-table`。
> 适用场景：CP/FT 测试数据查询结果（千万 die × 数十参数），前端表格需虚拟滚动 + Pass/Fail/Bin 染色。

## 适用场景

- 单次查询返回数万行 die 测试数据
- 列多（参数列 30-50 个）需冻结关键列
- Pass/Fail/Bin 染色（绿/红/蓝）快速识别
- 后端分页/游标，前端虚拟滚动

## 编号步骤

1. **虚拟滚动**：用 vxe-table / ag-grid virtual scroll，DOM 只渲染可见区（~50 行），不渲染全量
   ```javascript
   // vxe-table 配置
   <vxe-table height="600" :row-config="{height: 40}" :scroll-y="{enabled: true, gt: 50}">
   ```
2. **后端分页/游标**：前端不全量拉，按页（page/size）或游标（last_id）加载；首屏快、滚到底加载下一页
3. **列冻结**：关键列（die_id/x/y/bin）冻结左侧（`fixed: 'left'`），参数列横向滚动
4. **染色**：Pass/Fail 列单元格按值染色（config.state_colors.bin_palette）；状态列染色（device_status）
   ```javascript
   cellClassName: ({ row, column }) => {
     if (column.property === 'pass_fail') return row.pass_fail === 'P' ? 'cell-pass' : 'cell-fail';
     if (column.property === 'bin') return `cell-bin-${row.bin}`;
   }
   ```
5. **列动态**：参数列后端返回（不同测试项列不同），前端动态生成列定义，不硬编码
6. **导出**：海量数据不在前端导出（OOM），触发后端异步生成 CSV/Excel + 下载链接（邮件/通知）

## 伪代码（游标分页 + 虚拟滚动）

```javascript
data() { return { rows: [], loading: false, cursor: null, hasMore: true }; },
methods: {
  async loadNext() {
    if (this.loading || !this.hasMore) return;
    this.loading = true;
    const res = await this.$api.queryDie({ lotId: this.lotId, cursor: this.cursor, size: 500 });
    this.rows.push(...res.data);
    this.cursor = res.next_cursor;
    this.hasMore = res.has_more;
    this.loading = false;
  }
},
mounted() {
  this.$refs.table.on('scroll', e => {  // 滚到底加载
    if (e.scrollTop + e.clientHeight >= e.scrollHeight - 200) this.loadNext();
  });
  this.loadNext();
}
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 卡顿/崩溃 | 全量渲染 | 虚拟滚动 |
| OOM 导出 | 前端拼大文件 | 后端异步生成 |
| 列错位 | 参数列硬编码 | 后端返回列定义动态生成 |
| 翻页慢 | OFFSET 大分页 | 游标分页（last_id） |
| 染色看不清 | 只文字 | 单元格背景色 |

## 关联

- 数据来自 stdf-parser.md（param_measurement 表）
- 大量数据走列存（config.storage.columnar: clickhouse）聚合
- 染色配置 config.ui_system.state_colors.bin_palette
