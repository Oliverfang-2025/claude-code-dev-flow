# Phase Common Helpers

> 共享步骤片段。被 phase 文件以 `Read phases/_common.md §<section>` 方式引用，
> 替代 13 个 phase 中重复的 boilerplate（之前每个 phase 都复制 Load Learning / Capture Learning / Update Flow State）。

## §load-learning

每个 phase 启动时执行：

1. `Grep .dev-flow/learnings.md` 匹配 `[phase:NN]` 标签的条目（仅当前 phase 相关）
2. 不要全量加载整个 learnings.md（节省 token）
3. 找到的条目作为额外上下文：
   - 已知踩坑 → 主动避免
   - 历史失败模式 → 纳入决策
   - 已固化的模板优化 → 沿用

如无匹配条目，跳过此步。

## §config-preflight

每个 phase 读取 `.dev-flow/config.md` 后必须先运行 doctor：

```bash
python scripts/dev_flow_doctor.py --config .dev-flow/config.md
```

配置加载顺序：

- 未配置 `environments`：按顶层配置运行，单环境项目零侵入。
- 配置 `environments.base` 且未设置 `DEVFLOW_ENV`：顶层配置 + `environments.base`。
- 设置 `DEVFLOW_ENV=staging`：顶层配置 + `environments.base` + `environments.staging`；`dev` / `prod` 同理。
- `sites` 表示多基地/多工厂/多区域维度，正交于 `dev` / `staging` / `prod` 环境维度，不要互相替代。
- 环境覆盖层可以覆盖 `db.conn_string` 等字段，但数据库密码只能写 `password_env` 这类环境变量名，不写明文。

规则：

- `[必填-硬卡]` 缺失、空值、占位值（如 `my-project` / `example-project` / `ktg_mes`）或非法值 → 立即中止。
- `build.backend_full` 必须可执行；含 `cd <dir> && ...` 的构建命令必须先确认 `cd` 目标目录存在。
- `build.backend_port` / `build.frontend_port` 必须是数字。
- `paths.plan_dir` 必须存在；首次使用前由安装/初始化流程创建。
- `[必填-软提示]` 缺失只 WARN，但 phase 必须记录降级风险。

doctor 失败时，不得继续执行 Phase 05/06 的 build 命令；先修配置。

## §capture-learning

> 触发条件：本 phase 出现以下情况之一才记录（**不强制每次记录**）：
> - 编译/运行时错误根因（耗时 ≥10 分钟才定位）
> - 计划与实际偏差（plan 声称 X，实际是 Y）
> - 新发现的业务规则或代码模式
> - subagent 兜底协议触发（lint 通过但运行时 undefined）

记录命令（不要手写追加 `.dev-flow/learnings.md`）：

```bash
python scripts/dev_flow_state.py capture-learning \
  --learnings-file .dev-flow/learnings.md \
  --phase {NN} \
  --experience "{一句话经验}" \
  --trigger "{触发场景}" \
  --prevention "{预防措施}"
```

规则：

- `capture-learning` 会使用与 flow-state 同款文件锁，避免并发写入丢失。
- 写入前会扫描 password/token/api_key/连接串/私钥等敏感值，替换为 `<redacted>` 并输出 WARN。
- `.dev-flow/learnings.md` 超过 500KB 或跨季度时会自动归档到 `learnings.archive-{YYYYMM}.md`，主文件只保留归档索引和最近条目。
- 不要为"没什么特别的"硬凑条目（垃圾数据稀释好数据）。

## §update-flow-state

每个 phase 完成时更新 flow-state。主干优先使用 `state/flow-state.md` 中的 `## Phase Status` 表；旧的 `### Phase {NN}` 段落仅作兼容读取。

**唯一写入工具**：必须通过 `scripts/dev_flow_state.py update-phase` 更新状态；`scripts/dev-flow-set-phase.ps1` 只是薄包装。不要用 PowerShell `Get-Content` / `Set-Content` 或手工编辑含中文的 flow-state 文件。

```markdown
| {NN} | {Name} | completed | {验证命令/报告路径/产出文件/关键证据} | {YYYY-MM-DD HH:mm:ss} |
```

如果 phase 失败：

```markdown
| {NN} | {Name} | failed | {根因证据 + next_action} | {YYYY-MM-DD HH:mm:ss} |
```

硬规则：

- `completed` / `failed` / `skipped` 必须有非空 evidence。
- `skipped` 的 evidence 必须说明原因、风险和用户是否接受。
- 用 `scripts/dev_flow_state.py update-phase` 更新阶段；Windows 可调用薄包装 `scripts/dev-flow-set-phase.ps1`。用 `scripts/dev-flow-log.ps1` 追加 Verification / RED GREEN / Root Cause / Review / Waiver / Learning 证据。
- 不要用“测试通过了”替代证据；必须写明命令、报告路径、SQL/API 断言或浏览器操作结果。

## §gate-verification

每个 phase 完成前的 Gate 校验。自包含（v2.0 起不依赖外部 superpowers skill）。

### Iron Law

```
没有运行验证命令就不能声称完成。
违反此规则的字面意义即违反其精神。
```

如果你没有在本次消息中运行验证命令，就不能声称它通过了。

### Gate Function

```
在声称任何状态或表达满意之前：

1. IDENTIFY: 什么命令/操作能证明这个声称？
2. RUN: 执行完整命令（新鲜的、完整的）
3. READ: 完整输出，检查退出码，计算失败数
4. VERIFY: 输出是否确认了声称？
   - 如果否：用证据陈述实际状态
   - 如果是：用证据陈述声称
5. 然后才能：做出声称

跳过任何步骤 = 不是在验证
```

### 常见声称 vs 必要证据

| 声称 | 必须有 | 不够 |
|------|--------|------|
| 测试通过 | 测试命令输出: 0 failures | 上次的运行、"应该通过" |
| Lint 通过 | Lint 输出: 0 errors | 部分检查、推测 |
| 构建成功 | 构建命令: exit 0 | Linter 通过、日志看起来没问题 |
| Bug 已修复 | 测试原始症状: 通过 | 代码改了、假设修好了 |
| 回归测试有效 | Red-green 周期已验证 | 测试通过了一次 |
| Agent 完成 | VCS diff 显示变更 | Agent 报告 "success" |
| 需求满足 | 逐条 checklist 核对 | 测试通过 |

### 验证原则

1. **不看报告，看实际**：不信任"已完成"的声明，验证实际状态
2. **端到端验证**：不只是单元级别，验证完整用户路径
3. **边界条件**：测试边界和异常，不只是 happy path
4. **不跳过**：发现问题时必须修复，不推迟

### 执行方式

传入本 phase 的 Gate 清单（在 phase 文件 ## Gates 段定义），逐项验证：

- 按 Gate 清单逐项执行验证命令
- 跑验证命令 → 检查输出 → 不通过则阻止标记 completed
- 每个 Gate 条件必须有明确的通过/不通过判定

### 通用验证清单

- [ ] 产出物存在且非空
- [ ] 核心功能路径可执行
- [ ] 错误处理正确
- [ ] 无遗留 TODO / placeholder
- [ ] 与设计文档一致

### Red Flags — 停止

- 使用 "should"、"probably"、"seems to"
- 在验证前表达满意（"好了！"、"完美！"、"Done!"）
- 即将 commit/push/PR 前未验证
- 信任 agent 的成功报告
- 依赖部分验证
- 想着 "就这一次"
- 疲惫想结束工作
- **任何暗示成功但未运行验证的措辞**

### 借口 vs 现实

| 借口 | 现实 |
|------|------|
| "应该没问题了" | 运行验证 |
| "我很确定" | 确信 ≠ 证据 |
| "就这一次" | 没有例外 |
| "Lint 通过了" | Linter ≠ 编译器 |
| "Agent 说成功了" | 独立验证 |
| "我很累" | 疲惫 ≠ 借口 |
| "部分检查够了" | 部分证明不了什么 |
| "换个说法规则就不适用" | 精神优先于字面 |

## §completion-evidence

宣告以下任一短语之前 → 必须先输出**三列证据表**：

- "完成" / "已完成" / "搞定"
- "验证通过" / "测试通过" / "全部通过"
- "已修复" / "已修好"
- "启动成功" / "部署成功"
- "审查通过" / "合并完成"

### 模板

| 做了什么 | 怎么验的 | 证据位置 |
|---------|---------|---------|
| {具体变更} | {验证命令/操作} | {文件路径/日志行号} |

### 产物路径参考

证据位置必须指向正确目录，禁止输出到项目根：

| 产物类型 | 输出路径 |
|---------|---------|
| E2E 截图 | `{{config.paths.screenshot_dir}}` |
| 审查报告 | `{{config.paths.reports_dir}}` |
| 设计文档 | `{{config.paths.plan_dir}}` |
| 临时文件 | `.tmp/`（已 gitignore） |
| 代码地图 | `{{config.paths.codemaps_dir}}` |

### 反模式

| 反模式 | 正例 |
|--------|------|
| "已修复，请测试"没贴证据 | 必须给三列表格 |
| "编译通过"没贴日志路径 | 贴命令输出路径 |
| "测试跑过了"没贴报告路径 | 必须给报告/截图路径 |
| "所有都测了"没列清单 | 列出清单 + 每项结果 |
| 证据位置指向项目根目录 | 必须指向上表中的规范目录 |

### 例外（不需要三列证据）

- 纯文档变更
- 用户明确说"先做不要验证"
- 探索性问答（不涉及代码变更）
- 用户已在屏幕上看到结果

### 自检短语

写完结尾"完成"类话之前，问自己：
- 这三列里每一列我都能贴出来吗？
- 证据位置真的存在吗（不是想象的路径）？
- 用户能不能根据证据位置自己复现？

任一答 No → 不准说完成。

## §rulings

> 来源：泛化自 superpowers v6.3 Subagent-Driven Development 的 rulings-not-stalls 机制（源自一次因 controller 卡在可自裁问题上停摆近 9 小时的事故）。

### 什么时候裁、什么时候停

运行中的 flow **不等人**：遇到冲突、歧义、计划缺陷、想超的预算——自己裁，记入 flow-state 的 Rulings Log，继续跑。**只有 4 类事必须停下问用户**：

1. 不可逆 / 破坏性操作（删数据、force push、丢弃工作）
2. 安全敏感（凭据、权限、生产写入）
3. worktree 外的副作用（merge 到共享分支、push、发布）
4. 计划烂到每条路都是猜（真的一点点依据都没有）

### 裁决格式（Rulings Log 每行）

```
| {#} | {时间} | {裁了什么} | {为什么——依据是什么} | {错了的代价——如果这个裁决是错的，谁受伤、多疼} |
```

- "错了的代价"是必填项：写不出来的裁决说明你自己也不确定后果 → 归入第 4 类，停下来问
- 静默裁决被禁止：任何影响后续任务/文件的决策都必须出现在 Rulings Log，"死在表格里的裁决就是悄悄做的决定"
- Phase 11 commit 完成摘要必须全量呈报 Rulings Log（按序，每条带代价），用户有机会当场否决任何一条

## §clarification-threshold

开工前必须澄清的场景。命中任一即必须向用户提问确认。

### 5 种必问场景

1. **需求含多义词 + 无范围说明** → 必问具体维度
   - 优化：响应时间？吞吐？UX 卡顿？内存？
   - 导出：字段范围？文件格式？数据量？
   - 审批：单签/多签？批量？驳回回路？
   - 通知：渠道？时机？模板？
   - 导入：模板下载？校验规则？错误处理？
   - 搜索：字段？模糊/精确？高级筛选？
2. **跨 ≥ 3 模块影响** → 必问"是否分阶段"
3. **业务规则解释**（合规口径/审批层级/留档周期/状态机扩展）→ 必问
4. **用户原话 vs 项目惯例冲突** → 必问"以哪个为准"
5. **实施中发现改动范围超预期 3 倍** → 立即停止 + 必问

### 问法模板

```
X 有以下合理解读：
A) 解读一（含场景 + 优缺点 + 工作量预估）
B) 解读二
C) 其他

按当前理解会做 A，但 B 也合理。请确认。
```

### 约束

- 单任务内提问 ≤ 3 次；第 4 个问题自己整合决策事后汇报
- 禁止问的：命名/注释/缩进/lint 风格等微决策

### 允许"不问"的场景

- 用户原话明确（如"把字段长度从 50 改 100"）
- 引用已决策的文档（带文档 ID）
- 改 typo / 修 lint 警告 / 调整缩进
- 用户明示"按你判断做" / "随便选一个"
- 本会话已问过且用户已回答

### 反模式

| 反模式 | 后果 |
|--------|------|
| 默默选一种解读直接写代码 | 做错方向，返工 |
| 设计文档塞用户没要求的功能 | 范围蔓延 |
| 假设用户已确认（实际没有） | 交付不符预期 |
| 一次问 5+ 个问题 | 用户烦躁，最多 3 个 |

## §required-reading-pattern

每个 phase 文件的 `## Required Reading` 段统一格式：

```markdown
## Required Reading

执行本 phase 前必须 Read 项目级真源（如 `{{config.project_rules.*}}` 已配置）：

1. `{{config.project_rules.<rule_name>}}` — {为什么需要}
2. ...
```

如果 `config.project_rules.*` 字段缺失，phase **不静默跳过**，而是降级读取框架自带 fallback：`{skill_base}/references/governance/{rule_name}.md`，并输出 WARN 提示"项目应自定义 `.claude/rules/{rule_name}.md` 以覆盖框架默认规则"。若 fallback 文件也不存在，则跳过该 Required Reading 并 WARN（规则缺失，非静默）。

## §error-handling-pattern

每个 phase 的 `## Error Handling` 段统一格式。

### Iron Law

```
没有找到根因就不能提修复。
症状修复 = 失败。
```

如果你没有完成 Phase 1（根因调查），就不能提修复方案。

### BLOCKED / Resume Protocol

- Phase 开始先用 `scripts/dev_flow_state.py update-phase --status in_progress` 标记断点；`in_progress` 不要求 evidence。
- 每完成一个 Task 的代码或验证，调用 `scripts/dev_flow_state.py checkpoint --flow-id {flow-id} --phase {NN} --task-id {task-id} --state code_done|verified`。
- 检测到 `in_progress` + heartbeat 超时，调用 `scripts/dev_flow_state.py resume` 生成 `RESUME.md`。
- 恢复 = 重跑当前 Phase 验证 + 继续未完成 Task；已 `code_done` 但未 `verified` 的 Task 必须重跑 Gate。
- 绝不跳过已声明必需的验证；E2E 恢复必须重跑整个 P0 套件。

### 何时使用

对任何技术问题使用：
- 测试失败
- 生产 bug
- 意外行为
- 性能问题
- 构建失败
- 集成问题

**尤其在这些情况下使用：**
- 有时间压力时（紧急情况让猜测变得诱人）
- "只是一个快速修复" 看起来很明显时
- 已经尝试了多个修复方案时
- 之前的修复没生效时
- 没有完全理解问题时

### 四阶段调试流程

必须按序完成每个阶段，才能进入下一个。

#### Phase 1: 根因调查（提出任何修复之前）

1. **仔细阅读错误信息**
   - 不要跳过错误或警告
   - 它们通常包含确切的解决方案
   - 完整阅读堆栈跟踪
   - 记录行号、文件路径、错误码

2. **稳定复现**
   - 能可靠触发吗？
   - 确切的步骤是什么？
   - 每次都发生吗？
   - 无法复现 → 收集更多数据，不要猜测

3. **检查最近变更**
   - 什么变了可能导致这个？
   - git diff、最近提交
   - 新依赖、配置变更
   - 环境差异

4. **多组件系统中收集证据**

   当系统有多个组件（CI → 构建 → 签名，API → 服务 → 数据库）时：

   在提出修复之前，添加诊断工具：
   ```
   对每个组件边界：
     - 记录什么数据进入组件
     - 记录什么数据离开组件
     - 验证环境/配置的传播
     - 检查每层的状态

   运行一次收集证据，显示在哪里断裂
   然后分析证据识别失败组件
   然后调查那个特定组件
   ```

5. **追踪数据流**
   - 坏值从哪里产生？
   - 谁用坏值调用了这个？
   - 持续向上追踪直到找到源头
   - 在源头修复，不在症状处修复

#### Phase 2: 模式分析（在修复之前找到模式）

1. **找到可工作的示例** — 在同一代码库中找到类似的正常工作的代码
2. **对比参考实现** — 如果在实现某个模式，完整阅读参考实现，不要略读
3. **识别差异** — 正常的和损坏的之间有什么不同？列出每一个差异，不管多小
4. **理解依赖** — 这个需要什么其他组件？什么设置、配置、环境？它做了什么假设？

#### Phase 3: 假设与测试（科学方法）

1. **形成单一假设** — 明确陈述："我认为 X 是根因，因为 Y"
2. **最小测试** — 做最小的改变来测试假设，一次一个变量
3. **验证后继续** — 工作了？→ Phase 4。没工作？→ 形成新假设，不要叠加更多修复
4. **不知道时** — 说 "我不理解 X"，不要假装知道

#### Phase 4: 实施（修复根因，不修复症状）

1. **创建失败测试** — 最简单的复现，自动化测试优先，必须有才能开始修
2. **实施单一修复** — 一次一个变更，不搭便车改进，不捆绑重构
3. **验证修复** — 测试通过了？其他测试没坏？问题真的解决了？
4. **修复不起作用时**：
   - 停止
   - 计数：尝试了几次修复？
   - < 3 次：回到 Phase 1，用新信息重新分析
   - **≥ 3 次：停止，质疑架构**

#### 3+ 修复失败：质疑架构

**架构问题的信号：**
- 每次修复在不同地方暴露新的共享状态/耦合/问题
- 修复需要"大规模重构"才能实施
- 每次修复在其他地方产生新症状

**停止并质疑根本：**
- 这个模式从根本上合理吗？
- 我们是否"仅凭惯性坚持"？
- 应该重构架构还是继续修复症状？

**在尝试更多修复之前与用户讨论。**

### Red Flags — 停止并遵循流程

- "先快速修复，之后调查"
- "试试改 X 看看能不能行"
- "加多个变更，跑测试"
- "跳过测试，手动验证"
- "可能是 X，修一下"
- "没完全理解但可能行"
- "模式说 X 但我换个方式"
- "以下是主要问题：[列出修复方案但没调查]"
- 提出方案前没有追踪数据流
- **"再试一次修复"（已尝试 2+ 次时）**
- **每次修复在不同地方暴露新问题**

**以上全部意味着：停止。回到 Phase 1。**

### 借口 vs 现实

| 借口 | 现实 |
|------|------|
| "问题很简单，不需要流程" | 简单问题也有根因。流程对简单 bug 很快。 |
| "紧急情况，没时间走流程" | 系统化调试比盲目猜测更快。 |
| "先试这个，再调查" | 第一次修复定调。从一开始就做对。 |
| "确认修复有效后再写测试" | 未测试的修复不持久。测试先证明它。 |
| "多个修复一起省时间" | 无法隔离什么起效了。还会引入新 bug。 |
| "参考太长，我按模式适配" | 部分理解保证出 bug。完整阅读。 |
| "我看到问题了，修一下" | 看到症状 ≠ 理解根因。 |
| "再试一次修复"（2+ 次失败后）| 3+ 失败 = 架构问题。质疑模式，不要再修。 |

### Quick Reference

| Phase | 关键活动 | 成功标准 |
|-------|---------|---------|
| **1. 根因** | 读错误、复现、检查变更、收集证据 | 理解 WHAT 和 WHY |
| **2. 模式** | 找工作示例、对比 | 识别差异 |
| **3. 假设** | 形成理论、最小测试 | 确认或新假设 |
| **4. 实施** | 创建测试、修复、验证 | Bug 解决，测试通过 |

### 统一错误处理

```markdown
## Error Handling

| 失败类型 | 行为 |
|---------|------|
| 编译/运行时错误 | 系统化调试：观察→假设→验证→修复→记录 |
| stale in_progress | 生成 RESUME.md，重跑当前 Phase 验证，再继续 checkpoint 中未 verified 的任务 |
| 阻塞 ≥3 轮 | 输出问题暂停等待用户回复 |
| 不可恢复 | 向用户提问（见下方平台适配） |
```

具体失败模式由 phase 文件追加。

### 当流程发现"无根因"时

如果系统化调查发现问题是真正的环境问题、时序依赖或外部因素：

1. 你已完成流程
2. 记录你调查了什么
3. 实施适当处理（重试、超时、错误消息）
4. 添加监控/日志以供未来调查

**但：** 95% 的"无根因"案例是调查不完整。

## §database-operations

> 全局铁律，所有触及数据库的阶段（design / test-doc / e2e / verify / implement）共享引用。
> 在 phase 的数据相关 Step 或 Required Reading 中引用本节。

### Iron Law

```
凡涉及数据库的操作，必须输出可直接执行的完整 SQL。
描述性说明、伪代码、缺表名或缺 schema 的半成品 SQL，一律视为未完成。
```

### 适用范围

| 场景 | 必须给出 |
|------|---------|
| 建表 / 改表（DDL）| 完整 `CREATE TABLE` / `ALTER TABLE`，含字段类型、约束、索引、注释 |
| 测试数据准备 / 初始化 | 幂等可重复执行的 `INSERT`（`ON CONFLICT` 或先按业务键 DELETE 再 INSERT）|
| 落库验证 / 数据回查 | 完整 `SELECT`，含 schema、业务主键 WHERE 条件 |
| 测试数据清理 | 完整 `DELETE`，按业务字段定位，按外键依赖从叶子到根 |
| 数据修复 / 迁移 | 完整 `UPDATE` / `INSERT`，含 WHERE 范围与影响行数预估 |

### 反模式（禁止）

| ❌ 禁止 | ✅ 正确 |
|---------|--------|
| "删除相关表的数据"（描述性）| `DELETE FROM {{config.db.schema}}.t_xxx WHERE create_by = 'E2E';` |
| "执行清理脚本"（无具体 SQL）| 贴出完整可执行 SQL 语句 |
| 缺 schema 的 `SELECT * FROM t_xxx` | 带上 `{{config.db.schema}}.` 前缀 |
| SQL heredoc 含中文注释（编码风险）| 纯英文注释或无注释 |
| 多语句拼一条命令 | 拆开逐条，可单独执行 |

### 与生产业务逻辑的关系

生产环境的正常业务操作（用户在前端触发的增删改）仍走代码 / API / service，
由业务校验和事务保护，**不**用裸 SQL 绕过。本铁律约束的是：开发 / 测试 / 验证场景
下需要直接操作数据库时，给出的 SQL 必须完整可执行——不给描述、不给伪代码、不给半成品。

## §platform-adaptation

各 phase 文件中的专有工具调用，按平台降级：

| Phase 文件中写 | Claude Code | Codex | Gemini CLI | Copilot/Cursor |
|---------------|-------------|-------|-----------|----------------|
| `Skill("name")` | `Skill` 工具 | Read 文件执行 | `activate_skill` | Read 文件执行 |
| `Agent(type, prompt)` | `Agent()` | `spawn_agent()` | 子 agent | 串行执行 |
| `AskUserQuestion` | `AskUserQuestion` | 直接输出等待回复 | 直接输出等待回复 | 直接输出等待回复 |
| `EnterWorktree` | `EnterWorktree` | `git worktree add` | `git worktree add` | `git worktree add` |
| `ExitWorktree` | `ExitWorktree` | `cd` + `git worktree remove` | `cd` + remove | `cd` + remove |
| `TodoWrite` | `TodoWrite` | `update_plan` | markdown checklist | markdown checklist |

**降级原则**：功能不丢，速度可能变慢。
