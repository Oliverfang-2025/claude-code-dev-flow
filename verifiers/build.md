# Build Verify — 通用构建验证序列

> 来源：复刻自 OSAT-X 项目级 `build-verify` skill（Pattern: Sequential Workflow）。
> 命令通过 `.dev-flow/config.md` 注入，不绑定具体技术栈。
> 适用范围：多文件编辑后的标准化编译检查，预防"批量改完一编译大量错误"。

## 触发条件

| 触发场景 | 说明 |
|---------|------|
| Phase 06 implement 编译验证 | 每个模块完成后自动执行 |
| Phase 08 merge-verify / 10 verify | 合并时与业务验证前的编译确认 |
| 用户主动："验证构建" / "编译看看" | 手动触发 |

## 工作流（5 步硬门 + 可选前端产物审查，必须按序执行）

### Step 1: 清理环境（防止文件锁）

旧的运行进程可能锁定构建产物（Java 锁 jar、Node 锁 node_modules、Go 锁 binary）。

```bash
{{config.platform.process_list}}
# 若发现进程：{{config.platform.process_kill}}
```

> 不同 stack 的进程名筛选标识由项目在 `config.platform.process_list` 中定义。

### Step 2: 批量预扫描缺失依赖

**在执行编译前，先扫描所有已修改文件**。关键点：**一次性识别全部缺失**，不要逐个迭代修复。

按 `{{config.stack.language}}` 分支扫描策略：

#### Java 项目（stack.language == java）

扫描所有 `.java` 改动文件中使用但未 import 的类型。常见 import 速查：

| 类型 | 标准库路径 |
|------|----------|
| `Map`, `HashMap`, `List`, `ArrayList` | `java.util.*` |
| `Optional`, `Stream`, `Collectors` | `java.util.*` / `java.util.stream.*` |
| `LocalDateTime`, `Date` | `java.time.*` / `java.util.Date` |
| `@Override`, `@Deprecated` | 内置无需 import |

按 `{{config.stack.backend_framework}}` 追加项目特定 import 映射（详见 `patterns/backend/{{config.stack.backend_framework}}-error.md`，如 ruoyi → `patterns/backend/ruoyi-error.md`，可选）。

#### TypeScript / JavaScript 项目

扫描 `import` 语句一致性、循环依赖、未使用导出。

#### Python 项目

扫描 `from X import Y` 缺失、循环依赖。

#### Go 项目

`go mod tidy` 自动整理。

### Step 3: 执行模块级编译（非全量，快速反馈）

```bash
{{config.build.backend_full}}
```

**若编译失败**：
1. 收集**所有**报错文件和错误类型（不要只看第一个）
2. 一次性批量修复
3. 重新执行 Step 3

**若编译成功**：继续 Step 4

### Step 4: 测试编译验证 + 前端 Type Check

按 stack 启用：

| stack | 命令 | 说明 |
|-------|------|------|
| java + maven | `mvn test-compile` | 仅编译测试代码不运行 |
| java + gradle | `gradle compileTestJava` | 同上 |
| typescript | `tsc --noEmit -p tsconfig.test.json` | 类型检查不输出 |
| python | `python -m py_compile tests/**/*.py` | 语法检查 |
| go | `go vet ./...` | 静态检查 |

具体命令可在 `config.build` 增加 `test_compile` 字段（可选）。

前端 TypeScript 硬门：

| frontend / API 扩展 | 必跑命令 | 说明 |
|---------------------|----------|------|
| `{{config.stack.frontend}} == vue3` | `{{config.build.frontend_typecheck}}`，未配置时用 `npx vue-tsc --noEmit` | Vue SFC + TS 类型检查 |
| `{{config.stack.frontend}} == react` | `{{config.build.frontend_typecheck}}`，未配置时用 `npx tsc --noEmit` | React / TSX 类型检查 |
| `{{config.stack.frontend_api_ext}}` 为 `.ts` / `.tsx` | `{{config.build.frontend_typecheck}}` 或项目等价命令 | API DTO / 组件 props 类型检查 |

规则：
- `stack.frontend` 为 `vue3` / `react`，或前端 API / 页面扩展名为 `.ts` / `.tsx` 时，必须执行前端类型检查。
- 如果 `config.build.frontend_typecheck` 缺失且项目没有可推导默认命令，标记 BLOCKED，要求补配置。
- `frontend_lint` 通过不等于类型检查通过；两者都需要 evidence。

通过 → 继续 Step 5

### Step 5: 单元测试 + 覆盖率

优先使用项目自定义 `config.build.unit_test`；未配置时按 stack 使用默认命令：

| stack | 默认命令 | 说明 |
|-------|----------|------|
| java + maven | `mvn test jacoco:report` | 跑单测并生成 JaCoCo 报告 |
| java + gradle | `gradle test jacocoTestReport` | 跑单测并生成 JaCoCo 报告 |
| python | `pytest --cov --cov-report=term-missing` | pytest + coverage |
| go | `go test ./... -coverprofile=coverage.out` | Go 单测覆盖率 |
| typescript/javascript | `npm test -- --coverage` | Jest/Vitest 覆盖率 |

覆盖率门禁见 `verifiers/unit-coverage.md`，Service 核心方法默认行覆盖率阈值 >= 60%。

通过 → 若本次涉及前端构建产物，继续 Step 6；否则构建验证完成 ✅

### Step 6: 前端构建产物审查（可选）

触发条件：本次变更涉及前端路由、页面、组件、样式、打包配置、依赖升级，或配置了 `config.build.frontend_build`。

1. 执行 `{{config.build.frontend_build}}`，保留构建日志。
2. 检查 chunk 体积：
   - 若配置 `{{config.build.frontend_chunk_budget_kb}}`，单个 JS/CSS chunk 超过阈值需标记 WARN / BLOCK（按项目策略）。
   - 若未配置阈值，记录最大 5 个 chunk 及其 gzip/br 体积，作为 baseline。
3. 检查 sourcemap：
   - `{{config.build.frontend_sourcemap_policy}} == hidden`：允许 hidden sourcemap 上传监控系统，不公开到静态资源目录。
   - `disabled`：生产构建不得产出 `.map`。
   - `public-dev-only`：仅开发环境允许公开 sourcemap。
4. 若配置 bundle analyzer / stats 命令，归档报告到 `{{config.paths.reports_dir}}`。

前端产物审查通过 → 构建验证完成 ✅

## 常见编译错误速查（按 stack）

### Java

| 错误 | 原因 | 解决 |
|------|------|------|
| `cannot find symbol` | 缺少 import 或类名拼写错误 | 检查类名 + 加 import |
| `incompatible types` | JDK 9+ API 用在 Java 8 | 见 `patterns/language/jdk8-compat.md` |
| `method does not override` | 接口方法签名不匹配 | 对齐接口定义 |

### TypeScript

| 错误 | 原因 | 解决 |
|------|------|------|
| `Cannot find module` | tsconfig path 未配置 / 包未安装 | 检查 paths / 装包 |
| `Type X is not assignable to Y` | 类型不匹配 | 修类型或加断言 |

### Python / Node / Go

参考各 stack 官方文档；常见错误模式由项目级 `patterns/language/{lang}.md` 维护（可选）。

## 验证通过标准

- [ ] Step 3 命令零报错
- [ ] Step 4 测试编译零报错
- [ ] Vue3 / React / TypeScript 前端已执行 `frontend_typecheck` 或等价命令且零报错
- [ ] Step 5 单元测试通过，核心 Service 方法覆盖率达到阈值
- [ ] 前端构建产物（如适用）满足 chunk 体积阈值与 sourcemap 策略
- [ ] 无该 stack 通用 lint 警告

## 与项目级扩展的关系

如果项目想增加专属编译错误规则（如 RuoYi 框架的 Checkstyle 规则禁用 `Collectors.toList()`），可在项目根目录创建 `.dev-flow/build-rules.md`，dev-flow 在 Step 3 失败时会附加 Read 该文件作为修复指引（可选机制，未配置则跳过）。
