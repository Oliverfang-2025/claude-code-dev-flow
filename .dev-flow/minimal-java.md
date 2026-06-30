---
project:
  name: "{{your_project_name}}"
  default_branch: main
stack:
  language: java
build:
  backend_full: "{{your_backend_full}}"
paths:
  plan_dir: "PLAN/"
---

# Minimal Java Config

复制本文件为 `.dev-flow/config.md` 后，只替换 `{{your_project_name}}` 和 `{{your_backend_full}}`。

常见 `backend_full` 示例：

```yaml
backend_full: "mvn clean test"
backend_full: "mvn clean verify"
backend_full: "gradle test"
```
