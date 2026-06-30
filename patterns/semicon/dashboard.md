---
id: semicon/dashboard
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/dashboard
external_authority_required: true
---

# 封测产线监控大屏 Pattern（设备状态 + 良率 + SPC 告警）

> 启用条件：`config.patterns_enabled` 含 `semicon/dashboard` 且 `config.ui_system.visualization != none`。
> 通用大列表/实时推送/前端性能规则见 `patterns/backend/messaging.md`、`patterns/backend/large-table.md` 与 `patterns/frontend/virtual-scroll.md`；本文件只保留产线大屏行业语义。

## 行业视图

| 区域 | 数据 | 行业语义 |
|------|------|----------|
| 设备状态墙 | run/idle/down/maintenance | 颜色必须与车间状态定义一致 |
| 良率/OEE KPI | pass_qty/fail_qty/yield/oee | 按客户/产品/站点过滤 |
| SPC 告警 | 控制图规则命中 | 可跳转处置记录 |
| Bin 分布 | hard_bin/soft_bin | 使用 bin_palette |
| Lot 追溯入口 | lot_id/wafer_id | 一键跳 Lot trace |

## 行业门槛

1. **设备状态来源**：状态墙来自 SECS/GEM 或设备接口，不允许手工状态长期覆盖真实状态。
2. **告警闭环**：SPC/设备告警必须能进入处置详情，不只是大屏闪烁。
3. **客户/站点隔离**：大屏展示范围由当前站点/客户授权决定。
4. **暗色高对比**：车间屏默认 `industrial + dark`，但颜色含义必须可配置。
5. **降级可用**：实时通道断开时显示最后更新时间并降级轮询。

## 关联

- 设备协议：`patterns/semicon/secs-gem.md`
- SPC：`patterns/semicon/spc-control-chart.md`
- Bin 图表：`patterns/semicon/spc-chart.md`
- 通用消息：`patterns/backend/messaging.md`
