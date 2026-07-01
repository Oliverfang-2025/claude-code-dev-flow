---
id: semicon/workstation-terminal
domain: semicon
classification: domain-data
scope: industry-only
knowledge_boundary: domain-data
enabled_when:
  patterns_enabled:
    - semicon/workstation-terminal
external_authority_required: true
---

# 工位终端 Pattern（扫码枪焦点状态机）

> 启用条件：`config.patterns_enabled` 含 `semicon/workstation-terminal`。
> 适用场景：封测车间工位终端，操作员用扫码枪扫码 + 少量键盘输入完成工序进出站。

## 适用场景

- 进出站扫码（扫 Lot 条码 / Wafer ID / 操作员卡）
- 焦点常驻输入框，扫码枪 = 键盘输入（HID 设备，末尾带 Enter）
- 防重复提交（扫码枪可能连扫）

## 焦点状态机

| 状态 | 焦点元素 | 输入来源 | 校验 | 后继 |
|------|---------|---------|------|------|
| WAIT_LOT | lot-input | 扫 Lot 条码 | 后端校验 Lot 存在 + 当前工序对 | WAIT_OP |
| WAIT_OP | op-input | 扫操作员卡 | 校验权限 + 工序授权 | READY |
| READY | confirm-btn | 回车确认 | 预检（设备空闲/Recipe 匹配） | PROCESSING |
| PROCESSING | （只读） | 后端事件 | — | WAIT_LOT（下一 Lot） |

> **核心**：每个状态焦点唯一且强制；切状态前自动把焦点 set 回当前输入框，防止扫码枪输入丢失到错误元素。

## 编号步骤

1. **焦点常驻**：`autofocus` + `@blur` 强制 refocus（用户误点别处自动回来），扫码枪才能稳定输入
2. **回车即提交**：监听 `@keyup.enter`，扫码枪末尾 Enter 触发校验（不等用户点按钮）
3. **后端校验**：每个扫码值发后端校验（Lot 存在/权限/工序匹配），不前端硬编码规则
4. **反馈**：成功 → 绿色 + 成功音；失败 → 红色 + 蜂鸣 + 报错文字（车间噪音大，必须有声音）
5. **防重复提交**：扫码后立即 disable 输入 + 加载态，后端响应前忽略后续输入（扫码枪连扫）
6. **离线容忍**：断网时缓冲扫码事件，联网后批量补传（带幂等键，见 async-messaging.md）

## 伪代码（Vue2 + Element）

```html
<el-input ref="lotInput" v-model="lotCode" @keyup.enter.native="onLotScan"
          :disabled="state !== 'WAIT_LOT'" @blur="refocus" autofocus />

<script>
methods: {
  refocus() { this.$nextTick(() => this.$refs.lotInput.focus()); },
  async onLotScan() {
    if (this.loading) return;  // 防重复
    this.loading = true;
    try {
      const lot = await this.$api.validateLot(this.lotCode, this.currentOp);
      if (!lot) { this.beep('fail'); this.$message.error('Lot 不存在或工序不符'); this.refocus(); return; }
      this.beep('ok'); this.state = 'WAIT_OP'; this.refocusOp();
    } finally { this.loading = false; }
  },
  beep(type) {
    const ctx = new (window.AudioContext||window.webkitAudioContext)();
    const o = ctx.createOscillator();
    o.frequency.value = type === 'ok' ? 880 : 220;  // 成功高音/失败低音
    o.connect(ctx.destination); o.start(); setTimeout(()=>o.stop(), 150);
  }
}
</script>
```

## 关键陷阱

| 陷阱 | 触发 | 修复 |
|------|------|------|
| 扫码输入丢失 | 焦点跑到别处 | @blur 强制 refocus |
| 连扫重复提交 | 无 loading 锁 | disable + loading 态 |
| 车间听不见报错 | 只视觉提示 | 加蜂鸣（成功/失败不同频率） |
| 前端硬编码规则 | Lot 校验写前端 | 后端校验（规则会变） |
| 断网丢扫码 | 无缓冲 | 离线缓冲 + 幂等补传 |

## 关联

- 进出站联动后端 lot-state-machine.md
- 设备联机见 secs-gem.md
- E2E 扫码模拟用 Playwright `page.fill` + Enter（performance 模式适用）
