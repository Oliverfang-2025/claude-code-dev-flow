# 产线监控大屏 Pattern

> 启用条件：`config.patterns_enabled` 含 `semicon/dashboard` 且 `config.ui_system.visualization != none`。
> 适用场景：车间/生产部监控大屏，实时展示设备状态/良率/告警。

## 适用场景

- 多设备状态墙（run/idle/down/maintenance 染色）
- 实时良率/产出数字卡片（秒级刷新）
- 告警高亮 + 滚动（SPC 失控/设备故障）
- 布局：深色底/高对比（`config.ui_system.style: industrial`, `theme: dark`）

## 布局结构

```
┌─────────────────────────────────────────────┐
│  标题 + 时钟 + 整体 OEE/良率 KPI            │
├──────────────┬──────────────────────────────┤
│              │  设备状态墙（网格染色）       │
│  实时告警    │  run🟢 idle⚪ down🔴 maint🟡 │
│  滚动列表    ├──────────────────────────────┤
│  (SPC/设备)  │  产出趋势图（ECharts 折线）   │
│              │  + Bin 分布（饼图/柱图）       │
└──────────────┴──────────────────────────────┘
```

## 编号步骤

1. **刷新策略**（区分数据类型）：
   - KPI/状态墙：轮询（每 5-10s，简单可靠）
   - 告警/实时事件：WebSocket 推送（秒级，见 helpers 模式 11）
   - 趋势图：轮询聚合数据（前端不全量拉原始点）
2. **告警高亮**：新告警进列表 + 对应设备格闪烁（CSS animation 3s）；点击告警 → 跳详情/追溯
3. **数据卡片**：数字滚动动画（odometer/countup），避免突变跳变；超过阈值变红
4. **自适应布局**：大屏分辨率多变（1920/2K/4K），用 rem/vw + ECharts resize；全屏模式（F11 友好）
5. **降级**：WS 断开 → 自动降级轮询（保底可用）；图表库加载失败 → 显示数字降级版
6. **性能**：数据量大时前端节流（最多保留 N 个告警/趋势点），防 DOM 爆炸

## 伪代码（WebSocket + 降级轮询）

```javascript
// 实时告警 WS，断开降级轮询
function connectAlerts() {
  const ws = new WebSocket(`${wsBase}/alerts/stream`);
  ws.onmessage = e => addAlert(JSON.parse(e.data));
  ws.onclose = () => {
    this.$message.warning('实时连接断开，切换轮询');
    this.pollTimer = setInterval(() => this.fetchAlerts(), 5000);  // 降级
  };
  ws.onopen = () => clearInterval(this.pollTimer);  // 重连恢复 WS，停轮询
}
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| WS 断开大屏空白 | 无降级 | 自动降级轮询 |
| 数字突变跳变 | 直接赋值 | 滚动动画 |
| DOM 爆炸卡顿 | 告警/点无限累积 | 前端节流保留最近 N 条 |
| 大屏分辨率错位 | 固定 px | rem/vw + resize |
| 告警不闪没注意 | 只染色 | CSS 闪烁 + 滚动到顶 |

## 关联

- 数据源：secs-gem.md（设备状态）/ spc-control-chart.md（告警）/ stdf-parser.md（良率）
- WS 断言见 helpers/e2e-playwright-patterns.md 模式 11
- 配色见 config.ui_system.state_colors（device_status/bin_palette）
