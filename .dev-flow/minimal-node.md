---
project:
  name: "{{your_project_name}}"
  default_branch: main
stack:
  language: typescript
build:
  backend_full: "{{your_backend_full}}"
paths:
  plan_dir: "PLAN/"
---

# Minimal Node Config

复制本文件为 `.dev-flow/config.md` 后，只替换 `{{your_project_name}}` 和 `{{your_backend_full}}`。JavaScript 项目可把 `stack.language` 改为 `javascript`。

常见 `backend_full` 示例：

```yaml
backend_full: "npm test"
backend_full: "npm run lint && npm test"
backend_full: "pnpm test"
```
