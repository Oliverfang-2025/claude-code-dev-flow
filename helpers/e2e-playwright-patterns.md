# E2E Playwright 模式速查

> 10 个实战 Playwright 模式，供 E2E 测试编写时快速参考。
> 完整方法论见 `skills/dev-flow:e2e/SKILL.md`。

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
await page.goto('/login');
await page.fill('[placeholder*="用户名"]', username);
await page.fill('[placeholder*="密码"]', password);
await page.click('button:has-text("登录")');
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
await page.click('button:has-text("提交")');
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

## 通用原则

- **定位优先级：** 业务 placeholder → 表单 label → 显式 selector
- **等待策略：** condition-based（等元素/网络），不用固定 timeout
- **断言必须：** 每步操作后断言结果，不靠"下一步能走通"反向推断
- **截图留证：** 关键步骤截图，失败时自动截图
