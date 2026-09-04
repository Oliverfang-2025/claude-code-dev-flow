# Dev-Flow 状态追踪: {功能名称}

> flow-id: {YYYYMMDD_NN}
> created: {日期}
> design-doc: PLAN/{YYYYMMDD_NN}_xxx-design.md
> test-doc: PLAN/{YYYYMMDD_NN}_xxx-test-plan.md
> plan-doc: PLAN/{YYYYMMDD_NN}_xxx-plan.md
> worktree: {worktree路径，创建后填写}
> primary_repo_root: {primary_repo_root}
> flow_state_abs_path: {flow_state_abs_path}
> skill_base: {skill_base}
> preset: {quick|standard|full}
> requirement_id: {REQ-NNN 或 无}

## Phase Status

> Evidence-first machine-readable status table. `completed` / `failed` / `skipped` rows must include non-empty Evidence.
> 状态写入只能通过 `scripts/dev_flow_state.py update-phase`（或薄包装 `scripts/dev-flow-set-phase.ps1`）完成；不要手工编辑或用 PowerShell `Get-Content` / `Set-Content` 操作含中文状态文件。

| # | Phase | Status | Evidence | Updated |
|---|---|---|---|---|
| 01 | Design | pending |  |  |
| 02 | Design Review | pending |  |  |
| 03 | Test Plan | pending |  |  |
| 04 | Implementation Plan | pending |  |  |
| 05 | Worktree | pending |  |  |
| 06 | Implement | pending |  |  |
| 07 | Code Review | pending |  |  |
| 08 | Merge Verify | pending |  |  |
| 09 | E2E | pending |  |  |
| 10 | Business Closure Verify | pending |  |  |
| 11 | Commit | pending |  |  |
| 12 | Update | pending |  |  |
| 13 | Submit Learnings | pending |  |  |

## 🤖 自驱执行规则

> 无人值守模式用。每次会话开始先读本节，按规则自驱推进。

### 每次会话策略
0. **环境自检**（见下方），不通过则先修复环境
1. 读本 flow-state → 先找 `in_progress`（断点续跑）；没有 `in_progress` 时再找**第一个非 completed 的 Phase**
2. 读 `plan-doc` 对应 Phase 的任务清单
3. 按顺序执行该 Phase 全部 Task；每个 Task 完成代码或验证时追加 `.dev-flow-checkpoint/{flow-id}.json`
4. 执行完毕后过 **验证门禁**（见下方）
5. 验证通过 → commit → 更新本文件进度 → 检查下个 Phase
6. 有下个 Phase → 更新状态指引 → **主动结束会话**（留给下次 loop）
7. 没有下个 Phase → 标记 `COMPLETED` → 输出总结报告

### 环境自检（每次会话启动第一步）

| 检查项 | 命令 | 不通过时 |
|--------|------|---------|
| worktree 目录存在 | `ls {worktree路径}` | ❌ 标记 BLOCKED |
| 项目环境变量 | 按 `config.build.env_check` 中的每个键值对（backend_port_check、frontend_port_check、db_check）逐一执行 | `source .env` 或项目自定义 |
| 旧构建进程 | `{{config.platform.process_list}}` | `{{config.platform.process_kill}}` |
| 端口未被占用 | `netstat -ano \| findstr {{config.build.backend_port}} \| findstr LISTENING` | kill 占用进程 |
| 后端可编译 | `{{config.build.backend_full}}` | 修复后继续 |
| 前端依赖完整 | `{{config.build.deps_check}}` | `{{config.build.frontend_install}}` |
| 缓存服务可达（如 Redis）| 项目自定义 | 启动对应服务 |
| DB 可连通 | `{{config.build.db_health_check}}` | 检查 DB 服务 |

### 验证门禁（commit 前置，三层不可跳过）

**第一层：任务完整性**
- 当前 Phase 所有 Task Done？
- 新增/修改文件符合 Task 描述？
- 需求条目全部覆盖？
- 无本 Phase 外的额外改动？（精准手术）

**第二层：设计一致性**
- 字段/API 命名与设计文档一致？
- 权限三点一致？（菜单 SQL = `{{config.permissions.backend_annotation}}` = `{{config.permissions.frontend_directive}}`）
- 状态机/业务规则与设计状态图一致？
- UI 交互与线框图一致？

**第三层：代码正确性**
| 改动类型 | 验证项 |
|---------|--------|
| 后端代码 | `{{config.build.backend_full}}` BUILD SUCCESS |
| DDL 脚本 | `{{config.build.ddl_run}}` 零错误 + information_schema 确认列 |
| 前端代码 | `{{config.build.frontend_lint}}` + **Playwright 真实浏览器操作** + console 无新增 error |
| 前后端联动 | 启动后端+前端，模拟用户操作走一遍核心交互 |

**commit = 三层全部通过。lint 通过 ≠ 验证通过。**

### 错误恢复

| 问题 | 自动处理 |
|------|---------|
| 编译失败 | 修→重编（3轮）→ BLOCKED |
| subagent 代码运行时 undefined | 主进程修，不扔回 subagent |
| API 返回结构与 plan 不一致 | 以实际后端代码为准改前端 |
| 文件/方法不存在 | grep 找实际路径，修正 |
| 权限 403 | 补 `{{config.permissions.role_menu_table}}` + `{{config.permissions.menu_table}}` |
| 设计文档与实现有偏差 | 以设计为准修正代码 |
| 需求条目缺实现 | 补实现再 commit |
| 改动了不该动的文件 | git checkout -- 还原 |
| 浏览器交互走不通 | 修→重验（3轮）→ BLOCKED |
| 检测到 stale `in_progress` | 生成 `RESUME.md`，从当前 Phase checkpoint 续跑；已 `code_done` 未 `verified` 的 Task 必须重跑 Gate |

### 中断恢复

- Phase 开始时先标记 `in_progress`，无需 evidence；结束时必须改为 `completed` / `failed` / `skipped` 并写 evidence。
- checkpoint 写入 `.dev-flow-checkpoint/{flow-id}.json`，不污染 Phase Status 主表。
- 恢复时先重跑当前 Phase 验证，再继续未完成 Task；绝不跳过已声明必需的验证。
- E2E 恢复必须重跑整个 P0 套件。

### 容量与提交
- 每次会话跑 **1 个 Phase**（≤40 任务）
- 结束前：更新 flow-state + commit + 输出断点
- commit: `feat({模块}): Phase N — 描述`
- 仅本地 commit，**不 push**，**不自动 merge**

### 外部 API 凭证
- `.env` → `@Value` 读取，不硬编码
- 凭证缺失 → `@ConditionalOnProperty` 降级，不阻塞编译
- 获取路径写入设计文档 §5.4

### 代码审查
- 不走 codex，走 `quality-gate` + 专家 agent 并行
- 专家面板按 `helpers/expert-selector.md` 动态选择（基底 CTO/PM/架构师/审计 + 按 diff 的技术域 + AI 按 config.ai.enabled），数量不固定

## 质量门控

> 每个 Phase 结束时检查。用独立门控而非加权打分——关键项不能互相补偿。

### 硬门（🔴 必过，任一不过 → BLOCKED）

| 门 | 检查项 | 06 | 07 | 08 | 09 | 10 |
|----|--------|----|----|----|----|----|
| G1 | 任务覆盖：全部 Task Done + 无越界 + 需求全实现 | ✅/❌ | — | — | — | — |
| G2 | 编译+Lint：0 error + lint 0 error | ✅/❌ | ✅/❌ | ✅/❌ | — | — |
| G3 | 设计一致：字段/API/权限三点对齐，任一缺失 → ❌ | ✅/❌ | — | — | — | ✅/❌ |
| G4 | 浏览器验证：core path 通 + console 0 error | ✅/❌ | — | — | ✅/❌ | — |
| G5 | E2E 覆盖：P0 100% + P1 100% | — | — | — | ✅/❌ | — |

### 软门（🟡 不过可放行，但记录已知风险）

| 门 | 检查项 | 06 | 07 | 08 | 09 | 10 |
|----|--------|----|----|----|----|----|
| G6 | 业务闭环：审计路径+动线+前后端对齐+数据闭环 | — | — | — | — | ✅/🟡 |

**判定**：硬门全 ✅ → 🟢 放行 | 硬门有 ❌ → 🔴 阻塞 | 软门 🟡 → 放行 + 标注风险

### 已知风险记录
> 软门不通过时记录到此处
| Phase | 风险项 | 影响范围 | 计划修复 |
|-------|--------|---------|---------|
|       |        |         |         |

## 阶段进度

> 注：Phase 10 为 E2E（Phase 09）之后的业务闭环验证。

| # | 阶段 | 命令 | 状态 | 产出 | 完成时间 |
|---|------|------|------|------|---------|
| 1 | 设计 | /dev-flow:design | pending | design-doc.md | — |
| 2 | 设计评审 | /dev-flow:review | pending | review 意见 | — |
| 3 | 测试文档 | /dev-flow:test-doc | pending | test-plan.md | — |
| 4 | 实施计划 | /dev-flow:plan | pending | plan.md | — |
| 5 | 创建 worktree | /dev-flow:worktree | pending | worktree path | — |
| 6 | 代码实现 | /dev-flow:implement | pending | 代码变更 | — |
| 7 | WT 内 review | /dev-flow:code-review | pending | review 结果 | — |
| 8 | 合并验证 | /dev-flow:merge-verify | pending | 合并结果 | — |
| 9 | 合并后 e2e | /dev-flow:e2e | pending | 测试报告 | — |
| 10 | 业务闭环验证 | /dev-flow:verify | pending | 验证报告 | — |
| 11 | 提交 | /dev-flow:commit | pending | commit SHA | — |
| 12 | 更新 | /dev-flow:update | pending | 更新结果 | — |
| 13 | 学习提交 | /dev-flow:submit-learnings | pending | PR 链接 | — |
| 14 | 部署发布 | /dev-flow:deploy | pending | .reports/deploy/ 报告 | 独立（config.deploy.enabled） |
| 15 | 架构体检 | /dev-flow:arch-scan | pending | .reports/arch-scan/ 报告 | 独立（只读） |

## Review 记录

### Review #1: 设计文档评审
- 时间: —
- 参与专家: {按 expert-selector 实际选择填写，如 architect/backend/database}
- Critical: — / Important: — / Minor: —
- 结果: —

### Review #2: 代码评审（worktree 内）
- 时间: —
- 参与专家: {按 expert-selector 实际选择填写，如 backend/frontend}
- Critical: — / Important: — / Minor: —
- 结果: —

> full 预设在此 Review 内做 Round 2 交叉验证。合并后不再单独 review（Phase 08 merge-verify 已瘦身为仅合并+编译）。

## E2E 测试记录

### E2E #1: 合并后（Phase 09）
- 时间: —
- 用例: 通过 — / 失败 — / 跳过 —

## Git 信息

- Base SHA: —
- Head SHA: —
- Branch: —

## Learnings

| Phase | 日期 | 经验 | 触发 | 预防 |
|-------|------|------|------|------|
|       |      |      |      |      |

## Verification Log

| 时间 | 命令 | 结果 | 说明 |
|---|---|---|---|

## RED GREEN Log

| 时间 | 任务 | RED证据 | GREEN证据 | 说明 |
|---|---|---|---|---|

## Root Cause Log

| 时间 | 问题 | 根因层级 | 证据 | 修复 |
|---|---|---|---|---|

## Review Log

| 时间 | 类型 | Critical | Important | Minor | 结果 |
|---|---|---|---|---|---|

## Gate Waiver Log

| 时间 | Phase | Gate | 跳过原因 | 风险/接受人 |
|---|---|---|---|---|

## Rulings Log（裁决账本，v3.2 起）

> 运行中遇到的冲突/歧义/计划缺陷：能自己裁的就裁（格式见 `phases/_common.md §rulings`），**只有 4 类事必须停**：
> 不可逆/破坏性操作、安全敏感、worktree 外副作用（merge/push/发布）、计划烂到每条路都是猜。
> Phase 11 commit 前必须把本表全量呈报用户（"我做过哪些裁决"）——死在表格里的裁决就是悄悄做的决定。

| # | 时间 | 裁了什么 | 为什么 | 错了的代价 |
|---|---|---|---|---|

## Learning Log

| 时间 | 经验 | 写入位置 |
|---|---|---|
