# E2E Playwright Patterns

> 来源：复刻自 JS-CIM `e2e-playwright-patterns`。
> 启用条件：跑 `verifiers/e2e.md` 时自动 Read 本文件。

## Pattern 1: Toast 竞态（关键）

**问题**：操作触发 toast，立即下一步可能找不到 / toast 还没消失干扰下一步。

```javascript
// ❌ 错（不可靠）
await page.click('button#save');
await page.waitForTimeout(500);
await page.click('button#next');

// ✅ 对（用 waitForResponse 等真实 API 完成）
const responsePromise = page.waitForResponse(r => r.url().includes('/api/save'));
await page.click('button#save');
await responsePromise;
await page.click('button#next');
```

## Pattern 2: Date 序列化

**问题**：`new Date()` 直接传 API → 后端 JSON 反序列化崩。

```javascript
// ❌ 错
await page.fill('input[name=startDate]', new Date().toString());

// ✅ 对（YYYY-MM-DD）
await page.fill('input[name=startDate]', '2026-05-10');
```

## Pattern 3: Element UI 操作（如 `{{config.ui_system.framework}} == element-ui`）

| 操作 | 选择器要点 |
|------|----------|
| Date Picker | 点 input → 等 `.el-picker-panel` 出现 → 点日期 cell |
| Select 下拉 | 点 input → 等 `.el-select-dropdown` → 点 option |
| Cascader | 逐级展开 → 选叶子 |
| Dialog | 等 `.el-dialog__wrapper.is-visible` |
| Table 行操作 | 用 `text=...` 定位行 → `.el-button` 选按钮 |

## Pattern 4: 真实点击 vs evaluate

```javascript
// ❌ 错（卡片选中场景）
await page.evaluate(() => document.querySelector('.card').click());
// 不触发 @click.native / mousedown / focus

// ✅ 对
await page.click('.card');  // 真实事件序列
```

## Pattern 5: 登录会话复用

```javascript
// 第一次跑：登录后保存 storageState
await context.storageState({ path: 'auth.json' });

// 后续 spec：复用
const context = await browser.newContext({ storageState: 'auth.json' });
```

注意：跨角色测试（如 `{{config.test_accounts}}` 矩阵）必须每次 `browser.close()` 重开，不能复用。

## Pattern 6: 动态路由 404 防护

```javascript
// 访问后立即 expect URL 不是 404
await page.goto('/feature/edit/123');
await expect(page).not.toHaveURL(/.*\/404/);
await page.waitForSelector('.feature-edit-page');  // 等业务组件加载
```

## Pattern 7: Element UI 组件可访问性

部分组件没有可靠的 `id` / 唯一 class，用：

- `data-testid`（推荐项目统一加）
- `text=` 定位器（按可见文本）
- `nth=` 配合父级（脆弱，仅最后选择）

## Pattern 8: 异步加载等待

```javascript
// 表格数据加载
await page.waitForResponse(r => r.url().includes('/list'));
await expect(page.locator('.el-table__row').first()).toBeVisible();

// 不要：waitForTimeout(2000)
```

## Pattern 9: 截图

```javascript
await page.screenshot({
  path: '{{config.paths.screenshot_dir}}<feature>-step-N.png',
  fullPage: true
});
```

## Pattern 10: 失败诊断输出

```javascript
test.afterEach(async ({ page }, testInfo) => {
  if (testInfo.status !== testInfo.expectedStatus) {
    await page.screenshot({ path: `${testInfo.title}-fail.png` });
    const messages = await page.context().pages()[0].evaluate(() =>
      console.history?.filter(m => m.level === 'error')
    );
    console.log('Console errors:', messages);
  }
});
```
