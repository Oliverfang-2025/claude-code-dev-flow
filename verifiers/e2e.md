# E2E Verifier — 端到端测试编排

> 来源：复刻自 JS-CIM 项目级 `e2e-test` skill 的核心流程。
> 适用于已生成测试文档的 dev-flow Phase 08。

## 7 阶段流程（编排）

| Phase | 动作 | 产出 |
|-------|------|------|
| 0 | 环境检查 | 后端/前端/DB 可达；JAR 时间戳 vs 最新 commit |
| 1 | 分析前端代码 → 操作手册 | `<feature>-manual.md` |
| 2 | 操作手册 → 测试计划 | `<feature>-test-plan.md` |
| 3 | 测试计划 → Playwright 脚本 | `{{config.paths.e2e_dir}}<feature>.{{config.stack.test_ext}}` |
| 4 | 执行测试 + 自动诊断 | 报告 + 截图 |
| 5 | 失败修复后回归 | 通过率 |
| 6 | 生成最终报告 | `.reports/<feature>-e2e-report.md` |
| 7 | E2E 数据清理 | DB 测试数据回收 |

## Phase 0: 环境检查（关键）

### 0.1 服务可达性

```bash
{{config.build.health_check}}
curl -s -o /dev/null -w "%{http_code}" http://localhost:{{config.build.frontend_port}}
{{config.build.db_health_check}}
```

### 0.2 后端构建产物时间戳（防 stale jar）

```bash
# 获取构建产物时间 vs 最新后端代码 commit 时间
JAR_TS=$(stat -c "%Y" <build_artifact_path> 2>/dev/null || echo 0)
LAST_BE_COMMIT_TS=$(git log -1 --format=%ct -- '<backend src globs>')
[ "$JAR_TS" -lt "$LAST_BE_COMMIT_TS" ] && echo "❌ STALE — rebuild required" || echo "✅ up to date"
```

### 0.3 测试账号探测（如 `{{config.test_accounts}}` 配置）

```bash
for U in {{config.test_accounts.username[*]}}; do
  curl -s -X POST '<login_url>' -d '{"username":"'$U'","password":"<test_password>"}'
done
```

3 个账号都登录成功才进入 Phase 1，否则报告"账号矩阵缺失" + AskUserQuestion。

## Phase 1-3: 测试生成（参考 `prompts/test-doc-template.md`）

略。委托给项目级 e2e-test skill 或同等能力实现。

## Phase 4: 执行 + 自动诊断

```bash
npx playwright test {{config.paths.e2e_dir}}<feature>.{{config.stack.test_ext}}
```

失败诊断分类：

| 失败类别 | 处理 |
|---------|------|
| Selector 错误 | 修选择器（用 `data-testid` 优先） |
| Toast 竞态 | `waitForResponse` 替代 `waitForTimeout` |
| 登录会话过期 | `browser_close` 重开 |
| 数据冲突 | 检查测试数据 idempotent |
| 真实 Bug | 报告业务方 / 修代码 |

最多自动重试 3 次，失败仍打开 → 标记 BLOCKED + AskUserQuestion。

## Phase 5: 回归

修复后**全量重跑** P0+P1，不跳过未失败用例。

## Phase 6: 报告

```markdown
## E2E Report — <feature>
- Tested on: jar built at <ts> (commit <hash>)
- P0: {pass}/{total} | P1: {pass}/{total} | P2: {pass}/{total}
- Screenshots: {{config.paths.screenshot_dir}}
- Failures (if any): [类别 + 根因 + 处理]
- Verdict: passed | blocked
```

## Phase 7: 数据清理

测试结束后清理 DB 中的测试数据（按测试标记或固定 ID 范围 DELETE），避免污染下次跑。

## 真实角色矩阵原则（重要）

**禁止 admin 兼任所有角色**。admin 全权会掩盖：
- 菜单授权遗漏
- 接口权限不足
- 部门隔离逻辑
- 字段级权限

强制使用 `{{config.test_accounts}}` 中各专属角色账号跑对应场景。

## 与 Playwright 模式库联动

Read `helpers/e2e-playwright-patterns.md` 复用模式（toast 处理 / Date 序列化 / Element UI 操作 / 登录复用 / 404 防护）。
