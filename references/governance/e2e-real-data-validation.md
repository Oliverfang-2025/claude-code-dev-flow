# E2E 真实数据验证守则

> 通用规则 — 适用于所有使用 dev-flow 的项目。
> 项目级真源：`.claude/rules/e2e-real-data-validation.md`（缺失时降级读本文件）。
> 由 Phase 03（test-doc）和 Phase 08（e2e）加载。

## 适用范围

约束 E2E 测试用例的角色组织、数据策略、断言强度。
核心原则：**探测优先 + 真实角色矩阵 + No-bypass**。

## 真实角色矩阵（禁 admin 兼任）

E2E 用例必须按角色组织，每个角色有独立测试账号：

| 角色 | 账号（DCC 域示例） | 用途 |
|------|------------------|------|
| 作者 | author_test | 创建/提交 |
| 审核员 | dcc_test | 审核/批准 |
| 只读 | reader_test | 查看/下载 |

**禁止**用 admin 账号兼任业务角色——admin 绕过权限校验，无法验证权限三点一致。

> 项目应按行业域替换账号语义：
> - DCC 类项目：author/dcc/reader
> - 强领域项目：domain_expert（领域专家）/quality_owner（质量负责人）/operator（操作员）/auditor（审计员）等，按 `patterns/<domain>/gates.md` 调整
> - 其他域：按 config.test_accounts 自定义

## 探测优先

测试数据优先用**探测**而非硬编码：

1. **探测**：登录后查列表/搜索，取第一条真实记录的 ID 作为后续操作对象
2. **兜底创建**：探测为空时，先跑创建用例，再取新记录
3. **禁止**：硬编码 ID（`/doc/123`）—— 环境间不可移植

```javascript
// 正确：探测
const item = await page.locator('.list-row').first();
const id = await item.getAttribute('data-id');
await page.goto(`/doc/${id}/edit`);

// 错误：硬编码
await page.goto('/doc/123/edit');  // 换环境就 404
```

## No-bypass 原则

E2E 不允许跳过：

| 场景 | 错误做法（bypass） | 正确做法 |
|------|------------------|---------|
| 前端没做好 | 用 API 直接调后端"先验证后端" | 等前端，或前端先做 |
| 权限难测 | 用 admin 跳过权限 | 用对应业务角色账号 |
| 数据难造 | mock 掉断言 | 探测 + 兜底创建真实数据 |
| 用例 flaky | `test.skip()` | 修稳定性（等 selector / retry） |

兜底例外：修复成本 >> 当前任务范围 → 向用户提问（Claude Code: AskUserQuestion），**不允许私自 skip**。

## 用例组织（按角色 + 场景）

测试文档 §用例清单必须含：

| 用例 ID | 场景 | 执行角色 | 前置数据 | 断言 |
|---------|------|---------|---------|------|
| TC-PE-001 | 工艺工程师创建工艺路线 | pe_test | 探测或创建 | 列表可见 + 审计日志 |
| TC-QE-002 | 质量工程师审核受限 | qe_test | TC-PE-001 数据 | 无审核按钮 + 403 |

## 性能与稳定性

- selector 用语义化（role/label），避免脆弱 CSS class
- 异步等 `expect(poll)` 或 `waitFor`，禁 `sleep` 固定毫秒
- 有头慢速模式（slowMo ≥ 500ms）用于可观测；性能回归模式见 `helpers/e2e-playwright-patterns.md`

## 反模式

| 反模式 | 正确做法 |
|--------|---------|
| 全程 admin | 按角色矩阵分发账号 |
| 硬编码 ID/URL | 探测优先 |
| test.skip 掉 flaky | 修 selector/等待 |
| mock 掉断言 | 断言真实 DOM/DB |
