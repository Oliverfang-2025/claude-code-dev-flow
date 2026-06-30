# Quickstart 示例：加一个 hello 接口

目标：用 `/dev-flow:quick` 跑通一次最小端到端改动，理解 quick/lite 会产出哪些文件。

## 输入

```text
/dev-flow:quick 给当前服务加一个 GET /hello 接口，返回 {"message":"hello dev-flow"}，并补一个单元测试。
```

## AI 对话缩略样例

```text
User:
/dev-flow:quick 给当前服务加一个 GET /hello 接口，返回 {"message":"hello dev-flow"}，并补一个单元测试。

Assistant:
我会按 quick/lite 流程处理：先生成轻量 design 和 plan，再创建 worktree，实现接口与单测，最后做 code review 和 commit。

Assistant:
已创建 PLAN/20260701_01_hello-api-design.md，范围为 1 个 Controller + 1 个单测。

Assistant:
已创建 PLAN/20260701_01_hello-api-plan.md，任务：
1. 添加 HelloController
2. 添加 HelloControllerTest
3. 运行 backend_full

Assistant:
实现完成。验证命令：
- mvn test -Dtest=HelloControllerTest
- mvn clean test

Assistant:
code-review 未发现 Critical。已提交：feat: add hello endpoint
```

## 典型产物

```text
PLAN/20260701_01_hello-api-design.md
PLAN/20260701_01_hello-api-plan.md
PLAN/20260701_01_hello-api-flow-state.md
src/main/.../HelloController.java
src/test/.../HelloControllerTest.java
```

## 验收

```bash
curl http://localhost:8080/hello
```

期望：

```json
{"message":"hello dev-flow"}
```

## 注意

- quick/lite 不是直接改代码；它仍保留 design、plan、worktree、review、commit。
- 如果改动超过 3 个文件或牵涉 DB/E2E，应升级到 `/dev-flow:standard`。
