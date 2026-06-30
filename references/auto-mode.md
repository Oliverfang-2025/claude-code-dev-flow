# Auto Mode（无人值守模式 + 质量门控 + 错误处理）

> 从 SKILL.md 抽离的详细规则。SKILL.md 只保留概要 + 链接到本文件。
> 触发：用户通过 `/loop /dev-flow:standard` 等无人值守跑流程时按本文件规则执行。

## 适用范围

| 预设 | 复杂度 | 自驱模式 | 理由 |
|------|--------|---------|------|
| **standard** (M) | 4-15 文件 / 1-2 模块 | ✅ 适用 | 多 Phase 有集成点，自驱可大幅减少确认 |
| **full** (L) | 16+ 文件 / 3+ 模块 | ✅ 适用 | 完整流水线，自驱是必需品 |
| **quick** (S) | 1-3 文件 / 已知模式 | ❌ 不适用 | 3 步直接做完，没必要 loop |

## 启动方式

```
/loop /dev-flow:implement
# 或从其他中断点继续：
/loop /dev-flow:standard
/loop /dev-flow:full
```

## 质量门控系统

> 加权打分的问题：编译失败的项目不可能靠 E2E 满分"平均及格"。
> 采用独立门控——每个门独立判断，关键门是二元的（过/不过），不互相补偿。

```
🔴 硬门（MUST PASS — 有一条不过就 BLOCKED，不能进下个 Phase）

G1 任务覆盖      所有 Task Done + 无越界改动 + 需求全实现
G2 编译+Lint+安全扫描 `{{config.build.backend_full}}` 0 error + lint 0 error + 已配置安全工具通过
G3 设计一致性    字段/API/权限三点 = design-doc（任一缺失 → BLOCKED）
G4 浏览器验证    core path 走通 + console 0 新增 error
G5 E2E 覆盖      standard: P0 100% + P1 100%（硬门禁）/ full 额外 P2 ≥ 80%

🟡 软门（SHOULD PASS — 不过可放行但记录风险）

G6 业务闭环      审计路径 + 用户动线 + 前后端对齐

🔒 条件硬门（由启用的 `patterns/<domain>/gates.md` 动态注册；通用项目保持软门或不启用）

G7 领域数据完整性    仅当启用的 domain gates 注册为 hard 时 MUST PASS
   - gate 名称、触发条件、hard/soft 模式和 evidence 以 `patterns/<domain>/gates.md` 为准
   - 可注册审计、追溯、合规留档、链式哈希、回滚/对账等领域证据
   - 通用项目未启用 domain gates 时不额外阻断
```

### 判定逻辑

- 5 硬门全部 ✅ → 🟢 放行
- 任一硬门 ❌ → 🔴 BLOCKED，列出阻塞项
- 软门 ❌ → 🟢 放行，但 flow-state 标记 "已知风险: {软门名}"
- G7 条件硬门：对 `config.patterns_enabled` 中每个 `<domain>/<pattern>` 或 `<domain>/*`，若存在 `patterns/<domain>/gates.md` 且注册 G7 hard，则按硬门判定（❌ → BLOCKED）；未注册 hard 时按软门或跳过处理

### 各门检查清单

#### G1 任务覆盖

- [ ] 当前 Phase 所有 Task 标记 Done
- [ ] `git diff` 中每个变更文件可追溯到某个 Task
- [ ] `design-doc` §1 每条需求在本 Phase 或之前 Phase 有对应实现

#### G2 编译+Lint+安全扫描

- [ ] `{{config.build.backend_full}}` BUILD SUCCESS（后端变更时）
- [ ] `{{config.build.frontend_lint}}` 零错误（前端变更时）
- [ ] 如配置 `security.scan_tools`，`python scripts/dev_flow_security_gate.py --config .dev-flow/config.md` 返回 0；未配置时记录 WARN/SKIP

#### G3 设计一致性

- [ ] 代码字段名 grep 结果与 design-doc §13 表定义一致
- [ ] `{{config.permissions.backend_annotation}}` 值与 design-doc §5 权限矩阵一致
- [ ] 前端 `{{config.permissions.frontend_directive}}` 值 = 后端 `{{config.permissions.backend_annotation}}` = 菜单 SQL `{{config.permissions.perms_field}}`
- [ ] 任一权限点不一致 → 🔴

#### G4 浏览器验证

- [ ] 启动后端 + 前端
- [ ] `browser_navigate` → `browser_click` 走 core path → `browser_snapshot` 截图
- [ ] `browser_console_messages` 扫 error，无新增
- [ ] 核心交互走不通 → 🔴

#### G5 E2E 覆盖

- [ ] P0 用例 100% 通过
- [ ] P1 用例 100% 通过
- [ ] 失败用例有诊断记录并已修复后重跑

#### G6 业务闭环

- [ ] 审计演示路径可走通
- [ ] 用户操作动线不断裂
- [ ] 新增后端能力有前端入口
- [ ] 数据闭环 SQL 可执行且无孤立数据

## 自驱策略

> flow-state 模板已内置完整规则；本节为纲要。

- **环境自检**：worktree / 进程 / 端口 / 编译 / 依赖 / 缓存 / DB（命令来自 `{{config.build.*}}` `{{config.platform.*}}`）
- **断点优先**：启动时先找 flow-state 中的 `in_progress`；没有时再找第一个非 `completed`
- **每会话跑 1 个 Phase**：进入 Phase 先标 `in_progress`，完成 → 验证 → 打分 → commit → 结束
- **中断 checkpoint**：每个 Task 的 `not_started` / `code_done` / `verified` 写入 `.dev-flow-checkpoint/{flow-id}.json`
- **质量门控**：5 硬门全过才进入下个 Phase；任一不过 → 修复或暂停
- **commit 前置**：硬门全过 才 commit；**不 push**，**不自动 merge**
- **错误恢复**：编译/浏览器/权限问题自动修（3 轮上限），超限标记 BLOCKED 等用户决策
- **外部 API**：凭证 `.env` → `@Value` 读取 → 缺失 `@ConditionalOnProperty` 降级
- **代码审查**：走 `verifiers/quality-gate.md` + 2-3 专家 agent 并行
- **浏览器验证**：前端必须 Playwright 真实操作，lint 通过 ≠ 验证通过

## flow-state 中间进度管理

- 首次 `design` 阶段用 `state/flow-state.md` 模板创建（dev-flow 安装目录内），产出物写入项目 `PLAN/` 目录，模板已含完整自驱规则
- 后续每个 Phase 完成时更新 flow-state 中的阶段进度表
- checkpoint 不写入 flow-state 主表，只写 `.dev-flow-checkpoint/{flow-id}.json`
- 检测到 `in_progress` 且 heartbeat 超时，生成 `RESUME.md`：当前 Phase、`git diff --name-only`、失败日志末 20 行、checkpoint 和推荐恢复命令
- 模板中的 TODO 占位符（如 `{worktree路径}`）在 worktree 阶段填充

## 错误处理（汇总）

- 阶段执行失败 → flow-state 标记 `failed`，记录错误信息
- stale `in_progress` → 生成 `RESUME.md`；恢复时重跑当前 Phase 验证，再继续未 `verified` Task
- 环境自检不通过 → 自动修复（kill 进程 / 重编译 / 装依赖），修复不了标记 BLOCKED
- 编译失败 → Stop-and-replan，不硬推（最多 3 轮自动修复）
- Review 有 Critical → 自动修复最多 3 轮，仍失败则暂停等待用户决策
- E2E 测试失败 → 自动诊断 + 修复 + 重跑最多 3 次
- 浏览器交互走不通 → 调试修 → 重验（最多 3 轮）→ 标记 BLOCKED
- 设计文档与实现有偏差 → 以设计为准修正代码
- API 返回结构与 plan 不一致 → 以实际后端代码为准改前端
- 合并冲突 → 列出冲突文件，暂停等待手动解决
- E2E 中断恢复 → 重跑整个 P0 套件，不按单条 case 跳过

## 阶段依赖关系图

```
01-design ──→ 02-review ──→ 03-test-doc ──→ 04-plan ──→ 05-worktree
                                                               │
                                                               ▼
12-submit-learnings (可选)
       ↑
10-commit ←── 09-merge-verify ←── 08b-verify ←── 08-e2e ←── 07-code-review ←── 06-implement
                  │    │              │             │
                  │    └── review ──→ 修复 ──→ 重跑 ─┘
                  └── e2e 失败 ──→ 修复 ──→ 重跑 ────┘
```
