# Phase 06 — Implementation

> Trigger: `/dev-flow:implement` or automatic after worktree setup.

## Objective

Execute all code changes from the implementation plan in the correct order, with compile verification after each module.

## Pre-conditions

- Phase 4 (plan) completed
- Phase 5 (worktree) completed

## Required Reading

1. `{{config.project_rules.agent_strategy}}` §实施前核实协议（如未配置则 Read `{skill_base}/references/governance/agent-strategy.md`）
2. `{{config.project_rules.agent_strategy}}` §Subagent 实施后兜底协议（同上文件；未配置则框架 fallback）
3. `{{config.project_rules.schema_preflight}}` Step 3 ALIGN + Step 4 ALIGN-ALL（如未配置则 Read `{skill_base}/references/governance/schema-preflight.md`）
4. `{{config.project_rules.refactor_discipline}}` — 重构纪律（不留兜底默认值）；如未配置则 Read `{skill_base}/references/governance/refactor-discipline.md`

## Step-by-Step Instructions

### Step 0: Environment Self-Check（含平台适配说明）

> 图谱工具（get_minimal_context / query_graph 等）不可用时，跳过图谱步骤，用 Grep 替代。
> 执行任何 `{{config.build.*}}` 命令前，必须先运行 `scripts/dev_flow_doctor.py --config .dev-flow/config.md`；doctor 失败（缺必填、占位值、端口非法、`cd` 目标不存在）时立即停止。

| 检查项 | 修复 |
|--------|------|
| worktree 存在 `ls {worktree}` | ❌ BLOCKED |
| 项目环境变量（按 `{{config.build.env_check}}` 每个键逐一执行） | `source .env` 或项目自定义 |
| 旧构建进程 `{{config.platform.process_list}}` | `{{config.platform.process_kill}}` |
| 端口占用 `netstat -ano \| findstr {{config.build.backend_port}}` | kill 占用进程 |
| 后端可编译 `{{config.build.backend_full}}` | 修复 |
| 缓存服务可达（Redis 等，可选） | 启动对应服务 |
| DB 可达 `{{config.build.db_health_check}}` | 启动 DB |

### Step 0b: Load Learning Context
> 详见 `phases/_common.md §load-learning`

Read `.dev-flow/learnings.md`，提取本 phase 相关经验。

> Gates 接线：若项目启用 gates.edit_hooks（config + install --with-gates），编辑期拦截（BOM/明文凭据/直推保护分支）实时生效；被 deny 时按提示修正后重试，不得绕过。

### Step 1: Execute Tasks from Plan

按 plan-doc 任务清单逐项执行：
- Phase 06 进入时先标记 `in_progress`；每个 Task 初始为 `not_started`
- DDL 脚本优先执行，本地 DB 验证
- 后端顺序: 按 `{{config.stack.layer_order}}` 定义的层次（默认 DDL → 后端 → 前端）。Java/MyBatis 参考顺序：Domain → Mapper XML → Mapper Java → Service → ServiceImpl → Controller
- 前端顺序: API 文件 → 列表页 → 弹窗组件 → 路由配置
- 外部 API 凭证: @Value 读取 .env，缺失用 @ConditionalOnProperty 降级
- 编译验证: `{{config.build.backend_full}}`
- 每个 Task 代码完成后记录 checkpoint：`scripts/dev_flow_state.py checkpoint --flow-id {flow-id} --phase 06 --task-id {task-id} --state code_done`
- 每个 Task 通过对应 Gate 后记录 checkpoint：`scripts/dev_flow_state.py checkpoint --flow-id {flow-id} --phase 06 --task-id {task-id} --state verified`
- 编译前 kill 旧 Java 进程
- 编译失败: Stop-and-replan

### Step 2: Three-Layer Verification Gate

逐层验证，任一不过就修。全部通过才能 commit。

**Layer 1 — 任务完整性：**
- [ ] 当前 Phase 所有 Task Done？
- [ ] 变更文件与 Task 描述一一匹配？
- [ ] 需求条目全部覆盖？
- [ ] diff 无 Phase 外的额外改动？

**Layer 2 — 设计一致性：**
- [ ] 字段/API 命名与 design-doc 一致？
- [ ] 权限三点一致（菜单 = `{{config.permissions.backend_annotation}}` = `{{config.permissions.frontend_directive}}`）？
- [ ] 状态机/业务规则与设计状态图一致？
- [ ] UI 与线框图一致？

**Layer 3 — 代码正确性：**
- [ ] 后端：`{{config.build.backend_full}}` BUILD SUCCESS
- [ ] DDL：`{{config.build.ddl_run}}` 零错误 + information_schema 确认列
- [ ] 前端：`npm run lint --fix` + **Playwright 真实浏览器操作** + console 无新增 error
- [ ] 联动：启动后端+前端，模拟用户操作走一遍核心交互（打开菜单→填表→点击→看结果）

**核心原则：三层全部通过才能 commit。lint 通过 ≠ 验证通过。**

### Step 3: Quality Gate Check

按 flow-state 质量门控逐门检查：

**硬门（🔴 必过）**：
- [ ] G1 任务覆盖：全部 Task Done + 无越界 + 需求全实现
- [ ] G2 编译+Lint+安全扫描：mvn 0 + lint 0；如配置 `security.scan_tools`，`python scripts/dev_flow_security_gate.py --config .dev-flow/config.md` 必须 0
- [ ] G3 设计一致：字段/API/权限三点对齐
- [ ] G4 浏览器验证：core path 通 + console 0

4 硬门全 ✅ → 🟢 更新 flow-state，进入下一 phase
任一 ❌ → 🔴 BLOCKED，修复后重过

### Step 4: Update Flow State

- 更新 Phase 状态 + 完成时间
- 输出断点摘要（当前进度、下个 Phase、已知未解决问题）

### Step 5: Capacity Check

- 当前 Phase 完成 → 检查下个 Phase
- 有 → 更新状态指引 → **主动结束会话**
- 无 → 标记 COMPLETED

### Step 6: Capture Learning

Record to flow-state: `| {date} | {learning} | {trigger} | {prevention} |`

### Step 7: Prompt User

```
代码实现完成，建议下一步: /dev-flow:code-review
```

## Error Handling

| Condition | Action |
|-----------|--------|
| Compile failure | Stop-and-replan. Fix root cause. Do NOT push through. |
| Anti-hallucination miss | Re-verify path. Fix or create as needed. |
| Import error | Check actual package structure. Fix import. |
| Stale `in_progress` | Generate `RESUME.md`; rerun Phase 06 gates, then continue tasks not marked `verified`. |

### Graph-assisted Debugging（编译或运行时失败时）

当遇到难以定位的编译错误或运行时异常时，使用图谱工具追踪调用链。如果图谱工具（get_minimal_context / query_graph）不可用，跳过本节，用 Grep 替代追踪调用链。

```
get_minimal_context(task="debug {error description}")
semantic_search_nodes(query="{class or method name from stack trace}")
query_graph(pattern="callers_of", node="{failing method}")
query_graph(pattern="callees_of", node="{failing method}")
```

此步骤替代手动 Grep 追踪，快速还原完整调用链，缩短 Stop-and-replan 的分析时间。

