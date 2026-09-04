# Frontend Audit Gate — a11y / visual / artifact

> 可选门禁。当前端变更涉及页面、组件、路由、样式、交互或可访问性要求时启用。未配置命令时记录 WARN，不阻断通用后端任务。

## 触发条件

| 条件 | 行为 |
|------|------|
| `config.frontend_audit.enabled == true` | 必跑本 verifier |
| 变更包含 `{{config.paths.frontend_src}}`、路由、样式、组件库、设计 token | 建议启用，至少记录人工检查结果 |
| 纯后端 / DB / 文档任务 | 可跳过，记录 `N/A` |

## 推荐工具

| 能力 | 工具 | 示例命令 |
|------|------|----------|
| a11y 自动扫描 | `@axe-core/playwright` | `npx playwright test tests/a11y.spec.ts` |
| 键盘路径 | Playwright | `Tab` / `Enter` / `Escape` 脚本 |
| 视觉回归 | Playwright screenshot | `expect(page).toHaveScreenshot()` |
| 构建产物 | bundler stats / source-map-explorer | `npm run build && npm run analyze` |

## a11y 检查清单

- [ ] 页面主区域、导航、表格、弹窗有可识别 landmark / role / accessible name。
- [ ] 所有按钮、图标按钮、表单字段有 label、aria-label 或可见文本。
- [ ] 键盘可达：Tab 顺序合理；Enter/Space 可触发；Escape 可关闭弹窗；焦点不会丢失。
- [ ] 弹窗打开后焦点进入弹窗，关闭后焦点回到触发元素。
- [ ] 表单错误与字段关联；全局错误通过 aria-live 或可感知区域呈现。
- [ ] 颜色对比度满足 WCAG AA；颜色不是唯一状态表达。
- [ ] loading / disabled / empty / error 状态可感知。

## Playwright + axe 示例

```ts
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test('page has no serious accessibility violations', async ({ page }) => {
  await page.goto('/target-page');
  const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
    .analyze();

  const blocking = results.violations.filter(v =>
    ['critical', 'serious'].includes(v.impact || '')
  );
  expect(blocking).toEqual([]);
});
```

## 视觉回归（可选）

- 对稳定页面、关键弹窗、空态、错误态、暗色/浅色主题建立 baseline。
- 截图前固定时钟、随机数、测试数据、viewport、locale；隐藏动态时间戳和闪烁光标。
- 每个 locale 至少覆盖一张关键页面截图，避免文本膨胀导致布局破坏。
- 视觉差异应先归类为 intentional / regression / flaky，再决定是否更新 baseline。

## 构建产物审查

| 检查项 | 默认策略 |
|--------|----------|
| chunk 体积 | 单 chunk 超过 `config.build.frontend_chunk_budget_kb` 时 WARN / BLOCK（按项目配置） |
| sourcemap | 生产环境不得公开完整 sourcemap；允许 hidden sourcemap 上传到监控系统 |
| legacy polyfill | 仅按浏览器矩阵引入，不允许无边界全量 polyfill |
| 资源路径 | 静态资源 base path 与部署路径一致，避免刷新 404 |

## 输出格式

```markdown
## Frontend Audit Report

- Scope: {pages/components/routes}
- Commands:
  - {frontend_format}
  - {frontend_audit}
  - {visual_regression}
- a11y: passed | failed | skipped
- visual: passed | failed | skipped
- artifact: passed | warning | failed | skipped
- Evidence:
  - axe report: {path}
  - screenshots: {path}
  - bundle stats: {path}
```
