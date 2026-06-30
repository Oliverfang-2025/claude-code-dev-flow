---
id: semicon/spc-control-chart
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/spc-control-chart
external_authority_required: true
---

# SPC 控制图 Pattern（X-bar/R/Cpk + 西格玛判异）

> 启用条件：`config.patterns_enabled` 含 `semicon/spc-control-chart`。
> 适用场景：统计过程控制，实时监控工艺参数稳定性，失控自动 Hold。

## 适用场景

- CP/FT 关键参数（如 Vth/Idd/Bin 率）的 X-bar/R 控制图
- Cpk/Ppk 过程能力指数计算
- 失控规则触发 Lot Hold（联动 lot-state-machine.md）

## 西格玛判异 8 规则（Nelson Rules）

| 规则 | 描述 | 含义 |
|------|------|------|
| 1 | 1 点超出 ±3σ | 单点失控 |
| 2 | 连续 9 点同侧中心线 | 偏移 |
| 3 | 连续 6 点单调递增/递减 | 趋势 |
| 4 | 连续 14 点交替上下 | 振荡 |
| 5 | 连续 3 点中 2 点在 ±2σ 外 | 中等失控 |
| 6 | 连续 5 点中 4 点在 ±1σ 外 | 小偏移累积 |
| 7 | 连续 15 点在 ±1σ 内 | 变异过小（数据可疑） |
| 8 | 连续 8 点无一点在 ±1σ 内 | 变异过大 |

> 任一规则命中 = 失控 → 触发 Hold + 告警。

## 编号步骤

1. **数据窗口**：控制限基于历史样本（如最近 25-100 个子组）动态计算 CL/UCL/LCL，不固定
2. **子组定义**：按时间（每小时）或批次（每 Lot）分子组，子组大小 n（通常 4-5），算组均值 X-bar + 组极差 R
3. **控制限公式**：
   ```
   X-bar: CL = grand_mean, UCL/LCL = CL ± A2 * R-bar
   R:     CL = R-bar, UCL = D4*R-bar, LCL = D3*R-bar
   （A2/D3/D4 查 SPC 常数表，按子组大小 n）
   ```
4. **Cpk 计算**：`Cpk = min(USL-μ, μ-LSL) / (3σ)`；Cpk<1.33 预警，<1.0 不合格
5. **判异实时跑**：每个新测量点入窗后跑 8 规则，命中即写 spc_violation 表 + 触发 Hold
6. **Hold 联动**：失控 → 调 lot-state-machine.md 的 holdLot()，关联受影响 Lot（同设备/同 Recipe/同时段）

## 伪代码（判异）

```java
public void evaluateNewPoint(Long paramId, BigDecimal value) {
    ControlLimit lim = spcService.computeLimits(paramId);  // 动态窗口
    List<BigDecimal> window = spcService.getWindow(paramId, 8);  // 取近 8 点
    window.add(value);
    for (NelsonRule rule : NelsonRule.ALL_8) {
        if (rule.violated(window, lim)) {
            spcViolationRepo.save(new Violation(paramId, rule, value, now()));
            List<Long> affectedLots = lotFinder.byEquipmentRecipeWindow(...);
            affectedLots.forEach(lotStateMachine::holdLot);  // 联动 Hold
            alertBus.publish(new SpcOutOfControl(paramId, rule, affectedLots));
            break;  // 一条违规即够，不重复 Hold
        }
    }
}
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 控制限固定 | 用初始值永不更新 | 滑动窗口动态算 |
| 子组大小错 | 混用不同 n 查常数表 | 固定 n 或按 n 分组查表 |
| Cpk 用样本σ | 把短期σ当长期 | 区分 Cpk(σ_within)/Ppk(σ_overall) |
| 失控不 Hold | 只告警不动作 | 强制联动 lot-state-machine |
| 规则 7 误判 | 数据太集中判"可疑" | 规则 7 是警示非失控，仅告警 |

## 关联

- 测量数据来自 `patterns/semicon/stdf-parser.md`（param_measurement 表）
- Hold 联动 `patterns/semicon/lot-state-machine.md`
- 前端控制图见 `patterns/semicon/spc-chart.md`
