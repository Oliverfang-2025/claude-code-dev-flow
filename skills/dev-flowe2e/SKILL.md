---
name: dev-flow:e2e
description: "测试文档→Playwright脚本→执行→报告。Triggers: '/dev-flow:e2e', '跑 E2E', '测试', 'e2e'. Merge: dev-flow phase 08 + E2E methodology."
version: "2.0.0"
---

# E2E: 端到端测试

> 合并自 dev-flow phase 08 + E2E 测试方法论

## 前置检查

- 验证 flow-state 中 Phase 07 (code-review) = completed
- 前置不满足 → 提示先做 code-review / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## Part I: E2E 测试方法论

### 测试优先级

| 优先级 | 含义 | 要求 |
|--------|------|------|
| **P0** | 核心业务流程，失败 = 不可发布 | 必须 100% 通过 |
| **P1** | 重要辅助流程 | 必须 100% 通过 |
| **P2** | 边界条件、异常处理 | 建议通过 |

### E2E 编写原则

1. **测用户行为，不测实现** — 以用户操作视角写测试，不测内部 API 结构
2. **每条用例独立** — 不依赖其他用例的执行结果，可单独运行
3. **幂等数据** — 测试数据可重复创建，不与已有数据冲突
4. **真实操作** — Playwright 真实浏览器操作，不用 mock API
5. **等待策略** — 用 condition-based waiting（等待元素出现/网络空闲），不用固定 timeout

### 10 个 Playwright 模式



1. **Toast 竞态处理** — Toast 消失前截图，用 `waitForSelector` 而非 `sleep`
2. **Date 序列化** — 前后端日期格式不一致时的处理
3. **真实点击** — `click()` vs programmatic `dispatchEvent`，优先真实点击
4. **会话复用** — 多测试复用登录状态，避免每次重新登录
5. **表单填写** — `fill()` vs `type()`，select 下拉，checkbox/radio
6. **等待网络空闲** — `waitForLoadState('networkidle')` 使用时机
7. **下拉选择** — `selectOption()` 的正确用法
8. **文件上传** — `setInputFiles()` 处理
9. **iframe 处理** — `frame()` 嵌套定位
10. **多标签页** — `waitForEvent('popup')` 处理新窗口

### 失败诊断

E2E 失败时的排查步骤：

1. **看截图 + console 日志** — `page.screenshot()` + `console.messages`
2. **检查网络请求** — API 返回了什么？状态码？响应体？
3. **检查等待条件** — 是否在元素加载前就操作了？
4. **重跑确认** — 单独重跑失败用例，确认是稳定失败还是 flaky
5. **修复 → 重跑该用例 → 全量回归** — 不只跑修复的用例，确保无副作用

## Part II: Dev-Flow E2E 执行

### 执行步骤

Read `phases/08-e2e.md`，按指令执行：

1. **Environment Setup** — 启动后端+前端，确认可达
2. **Test Analysis** — 分析 test-doc 中的用例，确定 P0/P1/P2
3. **Script Generation** — 基于 Playwright 模式生成测试脚本
4. **Execution** — 运行测试，收集结果
5. **Diagnosis** — 失败用例诊断 + 自动修复（最多 3 轮）
6. **Regression** — 修复后全量重跑
7. **Report** — 输出测试报告到 flow-state

### 使用模板

- `skills/dev-flow:e2e/templates/spec.js.tmpl` — 测试脚本模板
- `skills/dev-flow:e2e/templates/test-plan.md.tmpl` — 测试计划模板

### 平台适配

| 平台 | 浏览器操作 | Agent 调用 |
|------|-----------|-----------|
| Claude Code | Playwright MCP tools | `Agent()` |
| Codex | Playwright CLI | `spawn_agent()` |
| Gemini CLI | Playwright CLI | 子 agent |
| Copilot/Cursor | Playwright CLI | 串行执行 |

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:verify`
