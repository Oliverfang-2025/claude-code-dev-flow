---
name: dev-flow:e2e
description: "测试文档→Playwright脚本→执行→报告。Triggers: '/dev-flow:e2e', '跑 E2E', '测试', 'e2e test'. Merge: e2e-test 通用化 + dev-flow phase 08 + verifiers/e2e.md."
version: "2.0.0"
---

# E2E: 端到端测试

> 合并自 e2e-test SKILL.md（通用化） + dev-flow phase 08 + verifiers/e2e.md

## 前置检查

- 验证 flow-state 中 Phase 07 (code-review) = completed
- 前置不满足 → 提示先做 code-review / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。E2E 相关配置：

```yaml
e2e:
  module_map:         # 模块名称到路径的映射
  test_accounts_ref:  # 默认引用顶层 test_accounts
  db_password: "{{env.PGPASSWORD}}"
  api_prefix: /api
```

## 8 阶段流程

| Phase | 动作 | 产出 |
|-------|------|------|
| 0 | 环境检查 | 服务可达 + JAR 时间戳核对 + 测试账号探测 |
| 1 | 分析前端代码 → 操作手册 | `<feature>-manual.md` |
| 2 | 操作手册 → 测试计划 | `<feature>-test-plan.md` |
| 3 | 测试计划 → Playwright 脚本 | `<feature>.spec.js` |
| 4 | 执行测试 + 自动诊断 | 报告 + 截图 |
| 5 | 失败修复后回归 | 通过率 |
| 6 | 生成最终报告 | `.reports/<feature>-e2e-report.md` |
| 7 | 数据清理 | DB 测试数据回收 |

## Phase 0: 环境检查

```bash
{{config.build.health_check}}
curl -s -o /dev/null -w "%{http_code}" http://localhost:{{config.build.frontend_port}}
{{config.build.db_health_check}}
```

JAR 时间戳核对（防 stale jar）和测试账号探测。

## Phase 1-3: 测试生成

分析前端代码 → 操作手册 → 测试计划 → Playwright 脚本。

### 使用模板

- `skills/dev-flow:e2e/templates/spec.js.tmpl`
- `skills/dev-flow:e2e/templates/api-chain.spec.js.tmpl`
- `skills/dev-flow:e2e/templates/test-plan.md.tmpl`
- `skills/dev-flow:e2e/templates/business-flow.md.tmpl`
- `skills/dev-flow:e2e/templates/operations-manual.md.tmpl`

## Phase 4: 执行 + 自动诊断

失败分类：Selector 错误 / Toast 竞态 / 登录过期 / 数据冲突 / 真实 Bug

最多自动重试 3 次，失败 → 标记 BLOCKED。

## Phase 5-7: 回归 + 报告 + 清理

修复后全量重跑 P0+P1，生成报告，清理测试数据。

## 真实角色矩阵原则

**禁止 admin 兼任所有角色**。强制使用顶层 `{{config.test_accounts}}` 中各专属角色。

## Dev-Flow Post-E2E Gate

1. P0 通过率 100%
2. P1 通过率 100%
3. 无阻塞性 business bug
4. 失败用例已诊断分类
5. DB 验证 SQL 已执行

## 执行步骤

Read `phases/08-e2e.md`，按指令执行完整流程。

### 平台适配

| 平台 | Playwright 执行 | 用户提问 |
|------|----------------|----------|
| Claude Code | `Bash: npx playwright test` | `AskUserQuestion` |
| Codex | `Bash: npx playwright test` | 直接输出等待回复 |
| 其他 | `Bash: npx playwright test` | 直接输出等待回复 |

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:verify`
