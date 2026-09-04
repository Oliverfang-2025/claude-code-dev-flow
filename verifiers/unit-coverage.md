# Unit Coverage Gate — 单元测试覆盖率门禁

> 目标：核心 Service / domain 方法必须有可复跑单元测试。覆盖率不是质量的全部，但没有覆盖率证据不能声称核心逻辑已验证。

## 可执行化（v3.1 起）

本门禁已接入 gates 执行保障层，不再只是文档约定：

| config.build 键 | 作用 | 未配置时 |
|---|---|---|
| `unit_test` | 单测命令，`verify-change --profile delivery/push` 自动执行，非 0 = FAIL | SKIP |
| `integration_test` | 集成测试命令，随 unit_test 一并执行 | 跳过该项 |
| `coverage_check` | 覆盖率断言命令（如 `mvn jacoco:check`），非 0 = FAIL | 跳过该项 |

**零测试语义**：测试命令以退出码 5 结束（python unittest/pytest "没有收集到测试"的约定码）时，checker 判 **WARN 而非 FAIL**——冷启动项目/纯非代码变更不被硬卡；WARN 提示本次交付若含代码变更须先补测试。真正 FAIL 留给"收集到了测试且有失败"。

```bash
node scripts/gates/checkers/unit-tests.cjs          # 单跑（--timeout 秒 可覆盖默认 600s）
node scripts/gates/verify-change.cjs --profile delivery  # 编排执行
```

**契约测试**：跨服务/前后端契约（schema diff、OpenAPI 对比等）属项目专属命令，
经 config `gates.custom_checks` 挂载（profile 建议 delivery），不在内置 checker 展开。

**测试分层归属**：phase 03 产出的用例分类中，UNIT → `unit_test` 命令；CHAIN/集成 →
`integration_test` 或 E2E（phase 09）；P0/P1 E2E → phase 09 observe 模式。

## 默认阈值

| 对象 | 默认阈值 |
|------|----------|
| Service 核心方法行覆盖率 | >= 60% |
| 新增/修改核心方法 | 至少 1 个 happy path + 1 个 exception/boundary 单测 |
| 工具不可用 | WARN/SKIP，但 PR evidence 必须说明原因和补齐计划 |

项目可在 CI 或构建工具中提高阈值；不得低于本默认值，除非有明确 waiver。

## 推荐命令

| stack | 命令 | 报告 |
|-------|------|------|
| Java + Maven | `mvn test jacoco:report` | `target/site/jacoco/index.html` / `jacoco.xml` |
| Java + Gradle | `gradle test jacocoTestReport` | `build/reports/jacoco/test/html/index.html` |
| Python | `pytest --cov --cov-report=term-missing --cov-report=xml` | `coverage.xml` |
| Go | `go test ./... -coverprofile=coverage.out && go tool cover -func=coverage.out` | `coverage.out` |
| TypeScript/JavaScript | `npm test -- --coverage` | `coverage/` |

## 检查步骤

1. 列出本次新增/修改的 Service / domain / use-case 方法。
2. 对每个核心方法，确认有对应单测文件和断言。
3. 运行对应 stack 的单测覆盖率命令。
4. 读取报告，确认核心方法或核心包覆盖率 >= 60%。
5. 对覆盖率不足的方法，补 happy path、exception path、boundary path。

## 不计入覆盖率完成的情况

- 只启动 Spring/应用上下文但没有断言。
- 只测 Controller happy path，Service 分支无断言。
- 单测依赖真实外部 API、真实 MQ 或不可控定时任务。
- 为了达标而只测 getter/setter、常量类、空方法。
- `@Disabled` / `skip` / 注释掉失败测试。

## Evidence 模板

```markdown
## Unit Coverage

| Module | Core Method | Test File | Cases | Line Coverage | Verdict |
|--------|-------------|-----------|-------|---------------|---------|
| order | OrderService.approve | OrderServiceTest | happy, invalid_state | 72% | passed |

Command: mvn test jacoco:report
Report: target/site/jacoco/index.html
Verdict: passed | skipped-with-warn | blocked
```
