---
name: dev-flow:e2e
description: "测试文档→Playwright脚本→执行→报告"
version: "3.1.0"
phase_index_ref: "phases/_index.yaml#09"
---

# E2E: 端到端测试

> Phase 09: 消费上游产物（design/test-doc/plan）→ 生成 Playwright 脚本 → 执行 → 报告

## 前置检查

- 验证 flow-state 中 Phase 08 (merge-verify) = completed
- 前置不满足 → 提示先做 code-review / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。配置中应包含：
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。
- `build.frontend_url` / `build.frontend_port` / `build.backend_port`
- `e2e.api_prefix` / `e2e.db_connection` / `e2e.test_accounts`
- `e2e.base_data_requirements`（基础数据需求）

## 跨阶段交叉引用

本 skill 聚焦 E2E 测试执行。上游阶段负责文档设计和测试用例定义：

| 通用原则 | 归属 | e2e 中的引用方式 |
|---------|------|-----------------|
| P0/P1/P2 分级模型定义 | `dev-flow:test-doc` | Part I 引用，补充执行层失败影响 |
| 四要素 OK 判定模型（Action/State/Data/Evidence）| `dev-flow:test-doc` | Part I 引用，补充 E2E 证据收集 |
| 通用测试原则（测用户行为/用例独立/幂等数据）| `dev-flow:test-doc` | Part I 不重复定义 |
| 前端组件分析 + 操作手册 | `dev-flow:design` 第 9/11 章 | Phase 1 有 design 时直接加载 |
| 业务流程扫描 | `dev-flow:design` 第 2 章 | Phase 1 有 design 时直接加载 |
| 测试用例生成（P0/P1/P2 结构化清单）| `dev-flow:test-doc` | Phase 1 有 test-doc 时直接加载 |
| 源码一致性校验（防幻觉）| `dev-flow:plan` | Phase 1 有 plan 时跳过交叉校验 |
| 环境健康检查 | `dev-flow:implement` Step 0 | Phase 0 引用 |
| 分析后行动 / 防幻觉 | `phases/_common.md §error-handling` | 全程遵循 |
| Git checkpoint tag 生命周期 | `dev-flow:commit` | e2e Phase 0 创建，commit Part I-B 管理清理 |
| 学习数据提交 | `dev-flow:submit-learnings` | Phase 4 输出到 flow-state |
| e2e 测试报告消费 | `dev-flow:merge-verify` | merge-verify Post-Merge E2E 复用 |
| 执行环境上下文 | `dev-flow:worktree` | Phase 0 读取 worktree 信息 |
| 代码修复 + 重建 + 重启 | `dev-flow:implement` | 生产代码 bug 标记 BLOCKED |

---

## Part I: E2E 执行方法论

### 测试优先级（引用 test-doc）

P0/P1/P2 分级模型和四要素 OK 判定模型由 `dev-flow:test-doc` 定义。本节仅补充 E2E 执行层语义。

#### E2E 执行层失败影响

| 级别 | 定义 | E2E 失败影响 |
|------|------|------------|
| **P0 阻断** | 主业务链关键节点 | 任一失败即全流程 FAIL，不可降级 |
| **P1 重要** | 支撑能力（版本配置、模板配置、非主链关键校验） | 允许失败但需记录风险，且不得破坏数据链 |
| **P2 可用性** | 页面可访问与核心控件可见 | 允许 warning，不阻断主链 |

#### E2E 执行层验收

每个 TC 的 OK 判定遵循 test-doc 定义的四要素（Action/State/Data/Evidence）。E2E 补充：
- Evidence 具体化为：Playwright 截图 + 视频 + chain-data errorContext
- Data 回查具体化为：API/DB 持久化验证（禁止仅靠 UI toast）

#### 全流程 OK 判定（preset 感知）

**standard 门禁：**
1. P0 用例 100% 通过
2. P1 用例 100% 通过
3. 关键数据链完整可追溯
4. 执行质量达标：无 404、无未处理二次弹框、无 error toast
5. 最终数据产物落盘

**full 额外门禁：**
6. P2 用例通过率 ≥ 80%
7. 所有 P2 失败用例必须有归因记录（脚本/环境/业务/数据四类）

### E2E 执行原则

4. **真实操作** — Playwright 真实浏览器操作，不用 mock API
5. **等待策略** — 用 condition-based waiting（等待元素出现/网络空闲），不用固定 timeout

> 原则 1-3（测用户行为、用例独立、幂等数据）由 `dev-flow:test-doc` 定义。

### 10 个 Playwright 模式

1. **Toast 竞态处理** — Toast 消失前截图，用 waitForSelector 而非 sleep
2. **Date 序列化** — 前后端日期格式不一致时的处理
3. **真实点击** — click() vs programmatic dispatchEvent，优先真实点击
4. **会话复用** — 多测试复用登录状态，避免每次重新登录
5. **表单填写** — fill() vs type()，select 下拉，checkbox/radio
6. **等待网络空闲** — waitForLoadState(networkidle) 使用时机
7. **下拉选择** — selectOption() 的正确用法
8. **文件上传** — setInputFiles() 处理
9. **iframe 处理** — frame() 嵌套定位
10. **多标签页** — waitForEvent(popup) 处理新窗口

---

## Part II: E2E 强制门禁规则库

> 以下门禁为 E2E 测试执行特有。测试用例设计规则由 `dev-flow:test-doc` 定义。

### 1. 字段输入策略门禁

- 先判定再输入：先识别控件类型与可编辑性，再执行输入动作
- readonly/disabled 字段严禁直接填写，必须通过上游选择或事件联动触发自动带出
- 所有选择类控件必须执行"选择动作 + 选中态断言"；只展开不算成功
- 多步骤弹窗场景必须覆盖所有关键栏位，禁止依赖默认值或历史状态假设
- 导入类场景若页面提供"下载模板"，则测试数据必须基于真实模板生成；禁止手工猜测列头

#### 字段输入动作矩阵（强制）

| 控件类型 | 允许动作 | 禁止动作 | 必须断言 |
|------|------|------|------|
| input | fill/clear+fill | 对 readonly/disabled 输入 | 值与预期一致 |
| input-number | 点击步进或 fill 数值 | 输入非数字文本 | 数值成功写入且非空 |
| select | 打开后选择具体 option | 仅展开不选择 | 已选文本/tag 可见 |
| treeselect | 展开树并选择节点 | 仅点击箭头不选值 | placeholder 消失且已选值可见 |
| date-picker | 按 value-format 填值或面板选择 | 任意字符串硬填 | 字段值符合格式 |
| dialog-picker | 打开选择器并选中行 | 直接往只读输入框 fill | 回填 id+code(+name) |
| 自动带出字段 | 通过上游字段触发联动 | 手工覆盖带出值 | 带出字段与来源数据一致 |

### 2. 提交流程与反馈门禁

- 每次提交后必须同步检查三类反馈：成功提示、错误提示、表单校验错误
- 如存在错误提示或校验文案，立即失败并记录错误，不允许继续链路后续步骤
- 对存在风险确认/二次确认的页面，必须显式处理确认框并记录处理结果

### 3. 落库验证门禁

- UI 提示成功不等于成功，必须执行 API/DB 回查
- 回查必须使用业务主键优先（id/code），必要时补充名称或关联键；禁止仅依赖首条列表数据
- 回查失败时必须就地终止并定位当前阶段问题，禁止带着不确定状态继续执行下游步骤

### 4. 依赖链推进门禁

- 上游实体未确认落库时，不得执行下游依赖动作
- 任何依赖链步骤都必须显式声明前置条件（状态、关联实体、可选项来源）并在执行前校验
- 若依赖选项为空，必须先验证前置状态是否满足，而不是降级为"随便选择"或跳过

### 5. 有头执行可见性门禁

- 用户要求有头测试时，必须使用 headed 模式执行并保留视频、截图、错误上下文
- **全屏强制**：有头模式下浏览器必须全屏启动（viewport: null + deviceScaleFactor: undefined + --start-maximized），确保完整展示 UI 页面，不允许小窗口执行
- **模拟人工操作节奏（有头可观测模式默认值）**：有头模式（`config.e2e.mode: observe`，默认）下所有交互动作（点击、输入、选择、导航）必须模拟真实人工操作速度，每个动作间必须插入可见停顿。Playwright CLI 脚本必须配置 `slowMo ≥ {{config.e2e.slowmo_ms}}`（默认 500ms，下限 300ms），让用户能实时观察每一步操作过程。禁止瞬时批量执行导致操作无法被肉眼追踪
- **性能回归模式（性能敏感场景）**：`config.e2e.mode: performance` 时，切换 headless + slowMo=0 + 断言关键动作耗时 P95 < `config.e2e.perf_p95_ms`（默认 800ms）。此模式用于终端/大屏/高频操作的性能验收，不做可观测性要求。详见 `helpers/e2e-playwright-patterns.md` 模式 12
- **MCP 工具驱动强制停顿（Iron Law，仅 observe 模式）**：当使用 Playwright MCP 工具（`browser_navigate` / `browser_click` / `browser_type` / `browser_fill_form` / `browser_select_option` / `browser_press_key` / `browser_hover` 等）直接驱动浏览器时，**每个动作执行完成后必须调用 `browser_wait_for` 或 `browser_take_screenshot` 插入可见停顿 ≥ slowMo 下限**，再执行下一个动作。MCP 工具没有 slowMo 概念、点完即过，不显式停顿 = 用户完全看不清操作过程。违反此条 = 违反门禁 #5（performance 模式豁免，因 headless 不可观测）
- 执行结束必须输出失败聚类：环境问题、脚本交互问题、业务门禁问题、数据落库问题
- 报告必须明确"阻断根因"和"下一步修复入口"，不允许只给表象错误
- 对上传/导入失败，必须额外记录真实请求 URL、HTTP 状态码、响应体摘要；禁止只记录页面 toast

### 6. 环境稳定性门禁（E2E 特定部分）

- 鉴权三连硬门禁：整套 E2E 前必须通过 POST /login -> GET /getInfo -> GET /getRouters（或等价接口）且全部成功，否则判定环境阻断
- success toast 脆弱性兜底：提交类步骤允许"toast 命中"或"弹窗关闭 + API/DB 回查命中"双路径判定，禁止仅靠单一 toast
- 通用环境健康检查（端口、进程、编译）遵循 `dev-flow:implement` Step 0 自检模式

### 7. E2E 产物一致性门禁

- E2E 测试产物统一落在 `output/skill-runs/{session_id}/` 目录下：manuals/ plans/ script/ data/ reports/
- 运行时证据落在 `.e2e-sessions/{session_id}/`：chain-data、截图、视频、日志
- 规则、计划、脚本、执行证据必须同源更新，禁止"脚本已改但文档未更新"

### 8. 前序 case 串行门禁

- 存在业务依赖链时，脚本必须启用 test.describe.configure({ mode: serial })
- 前序 case 失败后，后续 case 必须自动跳过，并在报告中标记为"前序阻断跳过"
- 串行模式下若后续 case 依赖前序 case 产出的运行态实体，则禁止仅单跑依赖 case 后直接下业务结论
- 最终结论必须来自"补齐前置数据后的定点回归"或"整套串行回归"

### 9. 实际 UI 文案观测门禁

- 定位优先级：`data-testid` / role+accessible name > i18n key 解析后的真实文案 > DOM 快照临时文本；禁止凭业务语义猜测按钮文案
- 列表行按钮、弹窗按钮、确认框文案必须以源码、i18n 字典、DOM 快照或错误上下文为准，并在脚本注释或操作手册中记录来源
- 多语言项目（`config.i18n.locales` 超过 1 个，或 `config.i18n.enabled=true`）必须记录 `locale -> i18n key -> resolved text`；缺 key / 缺 locale 文案优先判定为定位或实现阻断，不得误判为业务阻断
- 同一动作在"列表行 / 弹窗页脚 / 二次确认框"中可能使用不同 key 或文案，脚本必须分别建模
- 若真实文案与预期不同，优先改为 `data-testid` 或修正 i18n 解析/定位策略，再判断是否为业务问题

### 10. 环境重启后可达性复检门禁（E2E 特定部分）

- 任一前端/后端服务重启后，必须重新检查端口监听、首页可达、登录态恢复
- 浏览器测试若用户明确要求有头，重启后的首轮验证与后续补跑都必须继续使用 headed 模式
- 通用重启-重建-验证流程遵循 `dev-flow:implement` Step 0

### 11. 阶段产物落盘门禁

- 全量测试时，必须按阶段输出产物：操作手册（独立模式）、测试计划、执行脚本、验收汇总、链路数据摘要、最终结论摘要
- 每个阶段产物都必须标注本轮 sessionId、worktree 路径、执行日期，以及"已完成/未完成/阻塞项"状态

### 12. 404 与路由排查门禁

- 出现 404 时，必须按顺序检查：路由别名表 -> 动态路由接口 -> 菜单配置 -> 页面是否仍被旧 URL/旧菜单引用
- 若真实业务仍通过旧入口访问页面，允许增加兼容跳转；禁止只改测试脚本绕过线上真实入口
- 同类 404 必须按"alias 缺失 / 菜单配置错误 / 页面兼容入口缺失"三类归因，禁止只记录表象 URL

### 13. 列表检索与结果定位门禁

- 新增、导入、流转后的回查，禁止只盯首行、.first() 或默认排序结果；必须按业务唯一键在当前结果集中逐行命中
- 若 UI 列表存在延迟刷新、排序漂移、分页回跳，必须补"重新查询 + 扫描所有结果行 + 命中唯一键"的稳态逻辑
- 找不到目标行时，必须区分"数据未落库"和"UI 未刷新/过滤条件错误"

### 14. 最终汇报边界门禁

- 整套执行结束后，必须分别给出"Playwright 结果"和"spec 内部业务摘要结果"，禁止两者混报
- 若 Playwright 已全绿，但 spec 日志仍输出 FAIL/precondition/warning，必须单列为剩余风险
- 汇报中必须明确这些风险属于"阻断失败"还是"日志内业务提示"，避免误导用户放行
- 只有在"Playwright 通过 + spec 内部摘要无阻断风险"同时满足时，才可表述为"整套业务链路完全通过"

### 15. 搜索与定位稳定性门禁

- 检索控件定位顺序固定为：业务 placeholder -> 表单 label -> 显式 selector
- 禁止默认取首个 input 作为搜索框
- 每次写操作后，必须通过业务主字段执行一次可检索性验证

### 16. 运行时主键持久化门禁

- 关键实体必须同步持久化 id + code（必要时附带 name/status）
- 后续步骤读取实体时，优先用 id，其次 code，最后 name
- 任何一步检索失败必须立即停止链路并归因，禁止继续"碰运气"执行

---

## Part III: URL 与导航规则

### URL 规则（必须）

| 规则 | 说明 |
|------|------|
| **优先菜单导航** | 一律优先菜单点击导航，URL 直接访问仅作兜底 |
| **路由归一化** | 直达 URL 前先做 route alias normalize |
| **路由校验** | 每次环境变动后，用动态路由接口校验真实路径映射 |
| **集中路由表** | 禁止在 spec 内重复维护路由映射；统一复用 fixtures 中的路由别名表 |

### 导航稳定性规则

**navigateTo 标准流程：** 预热首页 -> 等待菜单可见 -> 跳转目标路由（优先菜单点击，兜底 URL） -> 校验非 404/非空白页

**统一重试策略：** 页面加载 3次/3s；API 响应 3次/10s；元素等待 3次/3s

### 交互规则

| 场景 | 规则 |
|------|------|
| Dialog 提交按钮 | 优先 `data-testid`；多语言项目用 i18n key 解析候选文案；不得绑死单语言文案 |
| 二次弹框处理 | 保存后先处理潜在二次弹框，再确保主弹窗关闭 |
| 只读字段 | readonly/disabled 禁止 fill，必须走选择器触发 |
| 行操作按钮 | 先选中/定位行再操作 |
| 选择控件 | 禁止只做展开动作；必须选择具体项 + 选中态断言 |
| 查询输入框 | 禁止默认首个输入框；必须按业务字段精确定位 |
| 列表行按钮 | 优先 `data-testid` 或 role；按文案定位时必须使用当前 locale 解析后的真实文案 |
| 导入动作 | 必须执行下载模板 -> 回填数据 -> 上传导入 |

### 断言规则

| 层级 | 用途 | 失败处理 |
|------|------|---------|
| 回归层 | 链路可用性检查 | 允许回退数据源并记录 warning |
| 验收层 | 严格业务验证 | 保留硬断言 |

超时：普通 CRUD 页面 3s/API 10s；长链路页面 10s/API 30s

---

## Part IV: 执行流程（Phase 0-4）

### 模式判定

```
IF design-doc 存在 && test-doc 产物存在:
  标准模式 → Phase 1 直接加载上游产物
ELSE:
  独立模式 → Phase 1 自行分析源码生成操作手册+业务流程+测试计划
```

### Phase 0: 初始化与安全检查

1. 会话初始化：生成 session_id、创建会话目录、初始化日志
2. 环境检查：按 `dev-flow:implement` Step 0 自检模式验证环境；追加 E2E 特有的鉴权三连验证
3. 测试账号准备：加载配置、验证权限、预热 Session
4. 基础数据检查：执行 `dev-flow:test-doc` 产出的幂等 SQL（如有）；否则按 config 中 baseDataRequirements 执行
5. Checkpoint Tag：先验证 git user identity（`git config user.name` + `git config user.email`），缺失则从主仓库或 global config 继承（`git -C {skill_base} config user.name`）。然后创建 Git tag `dev-flow-checkpoint-{session_id}`（生命周期由 `dev-flow:commit` Part I-B 管理）

**门禁：** 环境+账号+基础数据就绪

### Phase 1: 输入加载（条件分支）

#### 标准模式（有上游产物）

1. 加载 design 文档 → 提取第 2 章（业务流程）、第 9/11 章（API/页面定义）
2. 加载 test-doc 产物 → 获取 P0/P1/P2 测试用例、验收标准
3. 加载 plan 产物 → 获取依赖关系图
4. 输出 E2E 执行计划（执行顺序、环境配置、脚本级别依赖图）

#### 独立模式（无上游产物，如遗留系统）

1. **操作手册生成** — 分析前端组件源码 + API 文件 + 后端 Controller，产出 operations-manual.md
   - 使用模板：`templates/operations-manual.md.tmpl`
   - 验证：代码交叉校验（路径 vs router、字段 vs 源码、按钮 vs methods）
2. **业务流程扫描** — 从操作手册生成完整业务流程 + 模块依赖 + 联动链
   - 使用模板：`templates/business-flow.md.tmpl`
   - 验证：流程起点终点可追溯、实体流转可追溯
3. **测试计划生成** — 生成 E2E 测试计划（分级、测试数据、依赖关系图、验收标准）
   - 使用模板：`templates/test-plan.md.tmpl`
   - 验证：CRUD 覆盖、依赖链完整、必填字段覆盖

**门禁：** 标准=上游产物加载完成 / 独立=操作手册+业务流程+测试计划完整

### Phase 2: 测试脚本生成

**模式选择：** 单模块 CRUD → UI 驱动；跨模块全链路(3+模块) → API 驱动；混合 → 先 API 再 UI

**输入：** Phase 1 产物

**输出：** output/skill-runs/{session_id}/script/{module}.spec.js

**验证：** 选择器预检、Dry Run、断言一致、输入策略一致、导入场景一致

**门禁：** 脚本动作正确（只读不填、控件类型匹配）

### Phase 3: 执行 + 修复

```
FOR each TC:
    执行测试 -> 收集诊断 -> 记录产出
    if PASS: 继续
    else:
      - 暂时性错误 -> **retry 计数器**：重试 3 次（仅瞬态：网络抖动、服务闪断、超时）。retry 和 fix 使用独立计数器，retry 不消耗 fix 轮次
      - 测试脚本错误 -> **fix 计数器**：自动修复循环（最多 3 轮，仅限脚本层：选择器、等待策略、测试数据）。fix 计数器与 retry 计数器独立
      - 生产代码 bug -> 标记 BLOCKED，报告用户（修复由 dev-flow:implement 负责）
      - 落库失败 -> 直接判 FAIL 并定位

修复后重新执行所有已通过 TC（回归验证）
回归失败则回滚并重新诊断
```

> 自动修复范围严格限定在测试脚本层。生产代码问题标记 BLOCKED 后由 `dev-flow:implement` 接手。

**门禁：** 执行可验证（阶段落库命中、回归通过）

### Phase 4: 收尾与报告

**报告：** 测试概览、用例详情、自动修复记录、数据产出、Flaky Tests
**结果：** sessionId、result、p0PassRate、entities、failures、chainResults
**学习数据：** 将失败归因（四类：脚本/环境/业务/数据）写入 flow-state，供后续 `dev-flow:submit-learnings` 消费
**后续：** 输出完成信息 + 建议下一步: `/dev-flow:verify`

**门禁：** 产物可追溯（统一 run 目录、报告完整）

### 用户交互点

| 触发条件 | 选项 |
|----------|------|
| 前置数据缺失 | 创建/跳过/终止 |
| 权限不足 | 切换账号/跳过/终止 |
| 业务规则冲突 | 修改数据/跳过/终止 |
| 3 轮修复失败 | 手动修复/跳过/终止 |

---

## Part V: API 驱动全链路测试模式（Phase 2 Alternative）

> 当测试覆盖多模块跨状态链路时，优先使用 API 驱动模式。

### 标准架构

独立 API Context（不依赖 page fixture） -> CRUD API 封装 -> DB 辅助查询（可选） -> 会话状态管理

### 强制规则

**I. 后端 API 探索前置** — 必须先读 Controller + ServiceImpl，禁止凭猜测构造 payload
**II. API 调用校验** — 禁止仅判断 HTTP 200；必须校验业务 code + msg + 回查落库
**III. 实体 ID 持久化** — 每个创建实体必须回查并持久化 id + code
**IV. 串行执行** — test.describe.configure({ mode: serial, timeout: 300000 })；依赖缺失则 test.skip()
**V. Edit API 必填字段** — 调用 edit API 前必须先读 Controller 的 edit 方法识别校验字段

---

## Part VI: 链式数据传递机制

使用 chain-data.json 保存 TC 产出数据。tcId 格式：${MODULE_PATH}:TC-xxx

---

## Part VII: 实战模式库

| # | 问题 | 方案 |
|---|------|------|
| 1 | fill() 不触发框架响应式更新 | Ctrl+A + keyboard.type() + 原生 change/blur 事件 |
| 2 | 日期选择器阻断后续输入 | 禁止 Tab 切换，日期字段单独处理 |
| 3 | 多弹窗选择器命中错误 | :visible 伪类，限定弹窗底部 |
| 4 | 按钮文本子串匹配误操作 | 限定作用域 |
| 5 | 隐藏字段未填导致 422 | 框架内部 API 注入或直接 API 创建 |
| 6 | dropdown 未关闭拦截后续 | 选择后按 Escape |
| 7 | 多 Tab 选择器冲突 | Tab 容器 ID 精确定位 |
| 8 | localStorage 跨域 SecurityError | 先导航到前端页面再读取 |
| 9 | API 创建绕过复杂弹窗 | 直接 API 创建，刷新后 UI 操作 |
| 10 | DB 直插未补全校验字段 | DB 直插后补全所有业务校验字段 |
| 11 | 全屏有头配置（强制） | viewport:null + deviceScaleFactor:undefined + --start-maximized + slowMo:500ms（见门禁 #5） |
| 12 | 串行前序失败全部跳过 | 修复前序后重跑整套 |

---

## Part VIII: Playwright 工程实践

### 文件组织

specs/ 业务断言 | helpers/ 复用逻辑 | fixtures/ 配置 | artifacts/ 证据

### 页面对象边界

轻量 Page Object（稳定动作） + 业务 helper（跨页面链路）

### 配置基线

trace: on-first-retry | screenshot: only-on-failure | video: retain-on-failure | actionTimeout: 10000 | navigationTimeout: 30000 | CI: retries>=2, workers=1 | headed: slowMo=500ms + viewport=null + --start-maximized

### Flaky 治理

禁止 waitForTimeout/硬编码索引/任意 sleep。优先等待网络响应或元素状态。

---

## Part IX: 失败诊断

### 排查：截图+console -> 网络请求 -> 等待条件 -> 单独重跑 -> 修复+全量回归

### E2E 问题四类归因

| 类别 | 定义 | 处理 |
|------|------|------|
| 脚本类 | 选择器、等待策略、路由映射、断言口径、测试数据 | 自动修复（仅测试脚本） |
| 环境类 | 服务未启动、权限缺失、网络抖动、测试账号异常 | 补救标注，不判为业务失败 |
| 业务逻辑类 | 后端规则限制、真实业务校验失败 | 标记 BLOCKED，报告用户 |
| 数据前置类 | 缺少基础数据/主数据依赖 | 补基础数据，标注"环境补救" |

> 此四类归因结果在 Phase 4 写入 flow-state，供后续 `dev-flow:submit-learnings` 消费。

---

## Part X: 测试数据清理

### 清理原则

1. API 删除只适合草稿状态 — 非草稿状态的记录必须用 SQL
2. 外键约束必须按顺序删 — 先查 FK 关系，从叶子表到根表
3. 用业务字段识别测试数据 — 编码前缀 E2E-、创建人、备注标记、创建时间
4. 删除后验证 — 确认所有相关表 count = 0

### 清理流程

1. 查出目标模块的所有表和外键关系
2. 用业务字段识别测试数据
3. 按外键依赖从叶子到根删除
4. 对每个被清理的表执行 count 验证
5. 清理临时文件

### 注意事项

- DB 直查必须设置正确的 schema
- SQL heredoc 不含中文注释（编码兼容问题）
- 清理 scope 为测试数据回收；生产数据闭环验证由 `dev-flow:verify` 负责

---

## Part XI: Dev-Flow 集成

被 `/dev-flow:e2e` 编排调用时，先 Read `phases/09-e2e.md` 确认前置条件、P0/P1 门禁和下一阶段路由；本文件负责具体 E2E 执行方法。

### 执行步骤

1. **Environment Setup** — 按 implement Step 0 模式启动后端+前端
2. **Input Loading** — 条件加载上游产物或独立分析（见 Part IV Phase 1）
3. **Script Generation** — 基于 Playwright 模式生成测试脚本
4. **Execution + Fix** — 运行测试，失败诊断 + 自动修复（仅脚本层，最多 3 轮）
5. **Report** — 输出测试报告到 flow-state

### 使用模板

**核心模板（所有模式使用）：**
- skills/dev-flow-e2e/templates/spec.js.tmpl — UI 驱动测试脚本模板
- skills/dev-flow-e2e/templates/api-chain.spec.js.tmpl — API 驱动全链路测试脚本模板

**独立模式专用（无上游产物时使用）：**
- skills/dev-flow-e2e/templates/test-plan.md.tmpl — 测试计划模板
- skills/dev-flow-e2e/templates/operations-manual.md.tmpl — 操作手册模板
- skills/dev-flow-e2e/templates/business-flow.md.tmpl — 业务流程模板

### 平台适配

Playwright 工具映射：Claude Code 使用 Playwright MCP tools；其他平台使用 Playwright CLI。
完整平台适配规则见 `phases/_common.md §platform-adaptation`。

### 统一输出目录

output/skill-runs/{session_id}/：manuals/ plans/ script/ data/ reports/
.e2e-sessions/{session_id}/：运行时证据（chain-data、截图、视频、日志）

### 完成动作

Read `{skill_base}/phases/_common.md §update-flow-state`
Read `{skill_base}/phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:verify`

---

## 日志与证据规则

失败必留：错误栈 + 截图 + 视频 + chain-data errorContext
聚类：按可复现根因，不按表象错误计数

---

## 迭代记录

### 2026-05-15 (v4.0 — 阶段解耦)

- 8 Phase 重构为 5 Phase：0(初始化) → 1(输入加载/条件分支) → 2(脚本生成) → 3(执行+修复) → 4(收尾报告)
- P0/P1/P2 分级模型定义迁移至 `dev-flow:test-doc`，e2e 仅引用+补充执行层语义
- 四要素 OK 判定模型定义迁移至 `dev-flow:test-doc`
- 通用测试原则（1-3）迁移至 `dev-flow:test-doc`，e2e 仅保留执行层原则（4-5）
- Phase 1-3 操作手册/业务流程/测试计划改为条件执行：有上游产物直接加载，独立模式保留自行分析
- 操作手册/业务流程模板标记为"独立模式专用"
- 平台适配表移除，引用 `phases/_common.md §platform-adaptation`
- Git tag 生命周期移除，归属 `dev-flow:commit` 管理
- submit-learnings 调用移除，改为 flow-state 数据输出
- 跨阶段引用表扩展：新增 design/plan/merge-verify/worktree 引用

### 2026-05-15 (v3.1 — 去重精简)

- 4 专家组审核识别出与 test-doc/commit/submit-learnings/implement/verify 的重复内容
- 移除 Part XI (Git 提交规范) → 交叉引用 dev-flow:commit
- 移除 Part XII (迭代闭环) → 失败四类归因合并到 Part IX，闭环流程引用 dev-flow:submit-learnings
- 门禁从 19 条精简为 16 条（移除全量分析前置、代码-DB-制品一致性、用户输入优先级三个通用原则）
- Phase 0 环境检查交叉引用 dev-flow:implement Step 0
- Phase 3 测试计划交叉引用 dev-flow:test-doc
- Phase 5 自动修复严格限定为测试脚本层，生产代码 bug 标记 BLOCKED

### 2026-05-15 (v3.0 — 全量合并)

- 合并 dev-flow:e2e v2.0.0 + MES 项目 e2e-test skill v3.2 + 实战 playbook
- 整合 19 条强制门禁规则、API 驱动模式、12 个实战模式
- 新增测试数据清理、Playwright 工程实践、失败诊断
- 移除 MES 特定硬编码值，通过项目配置驱动
