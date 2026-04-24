# Dev-Flow 状态追踪: {功能名称}

> flow-id: {YYYYMMDD_NN}
> created: {日期}
> design-doc: PLAN/{YYYYMMDD_NN}_xxx-design.md
> test-doc: PLAN/{YYYYMMDD_NN}_xxx-test-plan.md
> plan-doc: PLAN/{YYYYMMDD_NN}_xxx-plan.md
> worktree: {worktree路径，创建后填写}

## 阶段进度

| # | 阶段 | 命令 | 状态 | 产出 | 完成时间 |
|---|------|------|------|------|---------|
| 1 | 设计 | /dev-flow:design | pending | design-doc.md | — |
| 2 | 设计评审 | /dev-flow:review | pending | review 意见 | — |
| 3 | 测试文档 | /dev-flow:test-doc | pending | test-plan.md | — |
| 4 | 实施计划 | /dev-flow:plan | pending | plan.md | — |
| 5 | 创建 worktree | /dev-flow:worktree | pending | worktree path | — |
| 6 | 代码实现 | /dev-flow:implement | pending | 代码变更 | — |
| 7 | WT 内 review | /dev-flow:code-review | pending | review 结果 | — |
| 8 | WT 内 e2e | /dev-flow:e2e | pending | 测试报告 | — |
| 9 | 合并+验证 | /dev-flow:merge-verify | pending | 合并结果 | — |
| 10 | 提交 | /dev-flow:commit | pending | commit SHA | — |

## Review 记录

### Review #1: 设计文档评审
- 时间: —
- 触发: 自动（design 完成后）
- 参与专家: mes-architect, mes-backend, mes-frontend, mes-database
- Critical: —
- Important: —
- Minor: —
- 结果: —
- 修复: —

### Review #2: WT 内代码评审
- 时间: —
- 触发: 自动（implement 完成后）
- 参与专家: mes-backend, mes-frontend, mes-database
- Critical: —
- Important: —
- Minor: —
- 结果: —
- 修复: —

### Review #3: 合并后代码评审
- 时间: —
- 触发: 自动（merge 完成后）
- 参与专家: mes-architect, mes-backend, mes-frontend, mes-database
- Critical: —
- Important: —
- Minor: —
- 结果: —
- 修复: —

### Review #4: Round 2 评审
- 时间: —
- 触发: 自动（Round 1 e2e 完成后）
- 参与专家: mes-backend, mes-frontend, mes-database
- Critical: —
- Important: —
- Minor: —
- 结果: —
- 修复: —

## E2E 测试记录

### E2E #1: WT 内测试
- 时间: —
- 用例总数: —
- 通过: — / 失败: — / 跳过: —
- 失败详情: —

### E2E #2: 合并后测试 (Round 1)
- 时间: —
- 用例总数: —
- 通过: — / 失败: — / 跳过: —
- 失败详情: —

### E2E #3: 最终测试 (Round 2)
- 时间: —
- 用例总数: —
- 通过: — / 失败: — / 跳过: —
- 失败详情: —

## Git 信息

- Base SHA: —
- Head SHA: —
- Commits: —
- Branch: —
- Push status: 待确认
