---
id: semicon/bigdata-table
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/bigdata-table
external_authority_required: true
---

# 封测海量测试数据表格 Pattern（CP/FT die/param 视图）

> 启用条件：`config.patterns_enabled` 含 `semicon/bigdata-table`。
> 通用虚拟滚动、游标分页、异步导出见 `patterns/frontend/virtual-scroll.md` 与 `patterns/backend/large-table.md`；本文件只描述 CP/FT 数据结构和行业展示语义。

## 行业数据形态

| 字段 | 说明 | UI 处理 |
|------|------|---------|
| lot_id / wafer_id | 批次与晶圆 | 固定列 |
| die_x / die_y | die 坐标 | 固定列，可跳转 wafer map |
| hard_bin / soft_bin | Bin 分类 | 按 bin_palette 染色 |
| pass_fail | P/F 结果 | 高对比标签 |
| param_* | 测试参数动态列 | 后端返回列元数据 |
| test_time | 测试时间 | 支持范围过滤 |

## 行业门槛

1. **动态参数列**：不同产品/测试项参数不同，前端不得硬编码参数列。
2. **Bin 染色**：hard_bin/soft_bin/pass_fail 使用 `config.ui_system.state_colors.bin_palette`。
3. **Wafer Map 联动**：die 坐标列可跳转或联动 wafer map，高亮同一 die。
4. **客户隔离**：查询条件必须带客户/站点约束或由后端权限注入。
5. **导出留痕**：大批量导出记录用户、客户、Lot 范围、导出原因。

## 关联

- 通用前端虚拟滚动：`patterns/frontend/virtual-scroll.md`
- 通用后端大列表：`patterns/backend/large-table.md`
- STDF 来源：`patterns/semicon/stdf-parser.md`
