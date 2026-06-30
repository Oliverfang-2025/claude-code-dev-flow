# E2E Playwright 模式速查

> 12 个实战 Playwright 模式，供 E2E 测试编写时快速参考。
> 完整方法论见 `skills/dev-flow-e2e/SKILL.md`。

## 1. Toast 竞态处理

Toast 消失快，需在消失前截图/断言。

```
// 用 waitForSelector 等待 Toast 出现，不用 sleep
await page.waitForSelector('.el-message', { timeout: 5000 });
const text = await page.locator('.el-message').textContent();
// 立即截图，Toast 可能 3s 后消失
await page.screenshot({ path: 'toast-proof.png' });
```

**Anti-pattern：** `await page.waitForTimeout(3000)` — 不可靠，在慢环境上仍可能错过。

## 2. Date 序列化

前后端日期格式不一致时，发送/断言必须统一。

```
// 前端 date-picker 输出 '2026-05-18'，后端期望 '2026/05/18'
const dateStr = '2026-05-18';
const formatted = dateStr.replace(/-/g, '/');

// 断言时比较标准化后的值
const cellText = await cell.textContent();
assert(cellText.includes(formatted));
```

**注意：** 检查 `value-format` 配置，不同 date-picker 可能输出不同格式。

## 3. 真实点击

优先使用 Playwright 真实点击，而非 JS 程序化触发。

```
// 好：真实浏览器点击
await page.locator('.el-button').click();

// 不好：程序化触发（不触发 mousedown/mouseup）
await page.evaluate(el => el.click(), element);
```

**何时用 evaluate：** 仅当元素被遮挡无法真实点击时，作为最后手段。

## 4. 会话复用

多测试复用登录状态，避免每次重新登录。

```
// setup: 登录并保存状态
// localeMessages 来自项目 i18n 字典；单语言项目可只保留 fallback。
const t = (key, fallback) => localeMessages?.[key] ?? fallback;
await page.goto('/login');
await page.getByTestId('login-username')
  .or(page.getByLabel(t('auth.username', /username|email/i)))
  .fill(username);
await page.getByTestId('login-password')
  .or(page.getByLabel(t('auth.password', /password/i)))
  .fill(password);
await page.getByTestId('login-submit')
  .or(page.getByRole('button', { name: t('auth.login', /log in|sign in/i) }))
  .click();
await page.context().storageState({ path: 'auth.json' });

// 后续测试复用
const context = await browser.newContext({ storageState: 'auth.json' });
```

## 5. 表单填写

根据控件类型选择正确的填写方式。

| 控件 | 方法 | 示例 |
|------|------|------|
| 普通输入 | `fill()` | `await locator.fill('文本')` |
| 逐字输入 | `type()` | `await locator.type('搜索词')` |
| 下拉选择 | `selectOption()` | `await select.selectOption({ label: '选项' })` |
| 复选框 | `check()` | `await locator.check()` |
| 单选框 | `click()` | `await locator.click()` |

**注意：** readonly/disabled 字段禁止 `fill()`，必须通过上游联动触发。

## 6. 等待网络空闲

在关键操作后等待网络请求完成。

```
// 提交表单后等待所有 XHR 完成
const submitButton = page.getByTestId('form-submit')
  .or(page.getByRole('button', { name: t('common.submit', /submit|save|confirm/i) }));
await submitButton.click();
await page.waitForLoadState('networkidle');
```

**时机：** 提交/保存/删除后。**不用于：** 页面加载（用 `waitForSelector` 更精确）。

## 7. 下拉选择

必须选择具体项并断言选中态。

```
await page.locator('.el-select').click();
await page.locator('.el-select-dropdown__item').filter({ hasText: '目标选项' }).click();
// 断言选中态
await expect(page.locator('.el-select .el-tag')).toContainText('目标选项');
```

**Anti-pattern：** 仅展开下拉不选择。

## 8. 文件上传

使用 `setInputFiles()` 处理文件上传。

```
const fileInput = page.locator('input[type="file"]');
await fileInput.setInputFiles(path.join(__dirname, 'test-data.xlsx'));

// 如需上传多文件
await fileInput.setInputFiles([
  path.join(__dirname, 'file1.xlsx'),
  path.join(__dirname, 'file2.xlsx'),
]);
```

## 9. iframe 处理

嵌套 iframe 中定位元素需先获取 frame。

```
const frame = page.frameLocator('iframe[src*="/preview"]');
await frame.locator('#target-element').click();

// 多层嵌套
const innerFrame = frame.frameLocator('.nested-iframe');
await innerFrame.locator('#deep-element').fill('值');
```

## 10. 多标签页

新窗口/标签页需监听 popup 事件。

```
const [newPage] = await Promise.all([
  page.waitForEvent('popup'),
  page.click('a[target="_blank"]'),
]);
await newPage.waitForLoadState('domcontentloaded');
// 在新页面操作
await newPage.locator('.detail-title').waitFor();
```

## 11. WebSocket 推送断言

> 适用场景：实时监控、大屏或高频状态看板，断言 WS 推送驱动了 UI 更新。

**思路**：拦截页面内 WS 消息 + `expect.poll` 轮询 DOM，在时间窗口内断言推送到达且 UI 反映。

```javascript
// 1. 注入 WS 拦截：在页面加载前 addInitScript 钩住 WebSocket.prototype
await page.addInitScript(() => {
  window.__wsMessages = [];
  const OrigWS = window.WebSocket;
  window.WebSocket = class extends OrigWS {
    constructor(...args) { super(...args);
      this.addEventListener('message', e => {
        try { window.__wsMessages.push(JSON.parse(e.data)); } catch { window.__wsMessages.push(e.data); }
      });
    }
  };
});

await page.goto('/dashboard');

// 2. 轮询断言：N 秒内 WS 收到特定事件 + DOM 反映
await expect.poll(async () => {
  const msgs = await page.evaluate(() => window.__wsMessages);
  return msgs.filter(m => m.type === 'LOT_HOLD').length;
}, { timeout: 10000, intervals: [500] }).toBeGreaterThan(0);

// 3. DOM 也应反映（告警高亮）
await expect(page.locator('.alert-row.hold')).toBeVisible();
```

**陷阱**：WS 在 `page.goto` 后才建立，`addInitScript` 必须在 goto 前注入；跨域 WS 需处理 origin。

## 12. 性能回归断言（performance 模式）

> 适用场景：`config.e2e.mode: performance`，车间终端/大屏性能验收，断言动作耗时 P95 < 阈值。

```javascript
const { E2E } = require('./spec');  // 模式与阈值来自 config 注入

test('lot list render P95 < threshold', async ({ page }) => {
  const samples = [];
  for (let i = 0; i < 20; i++) {           // 采样 20 次
    const t0 = Date.now();
    await page.goto('/lot/list');
    await page.locator('.lot-row').first().waitFor();
    samples.push(Date.now() - t0);
  }
  samples.sort((a, b) => a - b);
  const p95 = samples[Math.floor(samples.length * 0.95)];
  expect(p95).toBeLessThan(E2E.PERF.P95_MS);  // 默认 800ms
});
```

**注意**：performance 模式必须 headless + slowMo=0（见 SKILL.md 门禁 #5），否则 slowMo 会污染耗时。采样数 ≥20 才有统计意义。

## 13. 视觉回归（可选）

> 适用场景：页面布局、design token、响应式断点、暗色/浅色主题、i18n 文案长度可能影响 UI 时。

```javascript
test('settings dialog visual baseline', async ({ page }) => {
  await page.goto('/settings');
  await page.getByTestId('open-settings').click();
  await expect(page.getByRole('dialog')).toHaveScreenshot('settings-dialog.png', {
    animations: 'disabled',
    mask: [page.getByTestId('server-time')],
  });
});
```

**稳定性要求：**
- 固定 viewport、locale、测试数据、时钟和随机数。
- 动态时间、用户头像、图表动画、闪烁光标用 `mask` 或测试态隐藏。
- 每个关键断点至少保留一张 baseline；多语言项目至少覆盖默认 locale 和最长文案 locale。
- 视觉差异先归类为 intentional / regression / flaky，再决定是否更新 baseline。

## 通用原则

- **定位优先级：** 业务 placeholder → 表单 label → 显式 selector
- **等待策略：** condition-based（等元素/网络），不用固定 timeout
- **断言必须：** 每步操作后断言结果，不靠"下一步能走通"反向推断
- **截图留证：** 关键步骤截图，失败时自动截图
