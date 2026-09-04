# CHANGELOG

## [3.2.0] - 2026-09-01

### v3.2.0 上游方法论融合（superpowers v6.3 + mattpocock skills）

#### 第一批：八项直接注入（phase/模板增强）
- phase 01：frontier 批量提问协议（每轮全量就绪问题+推荐答案，事实归 agent 决策归用户，frontier 空才算澄清完）；领域副产物「澄清即落盘」（CONTEXT.md 术语表 + ADR 三条件门禁，helpers/domain-glossary.md）；原型可选通道（逻辑疑点单 HTML / UI 疑点 ?variant=，main 只留被验证的决策）
- plan-template：Global Constraints 块（精确值 verbatim 下传）+ 每任务 Interfaces 块（Consumes/Produces 签名）+ 任务右尺寸判据
- phase 03：可证伪三问（哪个生产变更会让它失败/期望值独立推导/断言行为不断言文本）
- phase 07：接收评审六步反应链（复述→对照代码验证→评估→实施）；禁表演式认同；部分理解=全停；YAGNI 反问；意见冲突不当和事佬
- phase 08：merge 冲突五步法（查一手意图/保留双方意图/不发明行为/永不 abort，替换"暂停转人工"）+ 收尾五条硬规则（路径先捕获/先测后删/untracked 保护/typed discard/只清自建目录）
- flow-state + _common + phase 11：Rulings 裁决账本（只有 4 类事停；每条带"错了的代价"；commit 前全量呈报）
- dev-flow-debug：Step 0 反馈回路体系（10 级回路阶梯 + 四项完成判据 + 复现率提升 + 最小化 + 3-5 个排序可证伪假设 + [DEBUG-xx] 插桩前缀 + seam 判定），五步改六步

#### 第二批：新能力
- router：任务分类（spike/bounded/architectural 三级分流，棘轮只升不降、分类说出口；bounded 走聊天内短设计+批准门+精简链）
- phase 15 /dev-flow:arch-scan：架构体检与重构立项（git 热点定范围→五类摩擦→删除测试→报告→立项 to-spec 或拒绝+ADR；只读不改码）

#### 第三批：元层
- references/writing-for-agents.md：文档/提示词写作标准（pointer 措辞/双负载预算/禁否定式/no-op 猎杀/失败类型选形式/micro-test 措辞微测）
- hooks/session-start：SessionStart bootstrap 重注入（startup|clear|compact——上下文压缩后流程状态恢复的钩子点）；register-hooks 同步注册

## [3.1.0] - 2026-09-01

### v3.1.0 测试金字塔 + 部署发布面

#### PR5: 单测/集成/覆盖率可执行化
- 新增执行型 checker `unit-tests`：执行 config.build.unit_test / integration_test / coverage_check，非 0 = FAIL；未配置 = SKIP（未配置 ≠ 通过）
- verify-change delivery/push profile 接入（单测套件 660s 超时 + exit 2 SKIP 语义）
- unit-coverage.md 可执行化：契约测试走 custom_checks 的路径说明 + 测试分层归属表（UNIT→unit_test、CHAIN→integration/E2E）
- phase 03 用例分类处加执行归属；doctor：verify_change 开启且 unit_test 空 → WARN

#### PR6: phase 14-deploy 部署发布编排（可选，config.deploy.enabled）
- 五步编排：预检 → push 门禁（复用 verify-change --profile push）→ 回滚声明（先于部署）→ 部署 → 健康检查
- 纪律边界：部署命令只经 /dev-flow:deploy 编排执行不可手写绕过；门禁跳过须 Waiver；生产目标显式确认
- 独立 phase（同 12/13 模式，不进 preset 主链）；references/deploy.md + doctor deploy 体检
- router 正文版本节补齐 v3.0.0 漏更

## [3.0.0] - 2026-09-01

### v3.0.0 完整工程开发整套 skill（⚠️ BREAKING：paths 字段更名，迁移见 docs/migration-guide-v2-to-v3.md）

#### PR1: 配置纯净化 + 品牌统一
- `paths.java_src→backend_src`、`java_mapper_xml→orm_mapping`、`vue_src→frontend_src`、`vue_api→frontend_api`、`vue_router→frontend_router`（BREAKING）
- 配置示例默认值中性化（spring-boot 默认框架、8080/8081 端口、app_db、push_target_pattern 不再默认）
- phases/10/11 权限与推送目标占位符化；plan/implement Required Reading 改走 project_rules + 框架 fallback
- api-chain 模板 mysql 分支凭据修复；9 处溯源标注对外品牌统一为 OSAT-X（插件名/命令前缀不变）

#### PR2: gates 执行保障层（可选开启，默认零侵入）
- 统一 checker 运行时 + 6 内置 checker（sensitive-output / integration-hygiene / worktree-ownership / governance-link / config-drift / evidence-report），泛化自 OSAT-X 主仓 checker 41/40/43/28/29/35
- verify-change 内核：dev/commit/delivery/push 四 profile、指纹缓存、证据落盘、custom_checks 扩展点、ref-guard
- hook-dispatcher 编辑期拦截（BOM/明文凭据/直推保护分支，fail-open）+ install `--with-gates`
- push-verified 两步走 + pre-push 受保护分支拦截；doctor gates 体检；references/gates.md

#### PR3: requirements 需求池模块（可选开启）
- init-pool / new-requirement（目录锁原子 ID）/ check-pool 四项对账，泛化自 OSAT-X 主仓统一需求池 v2
- `/dev-flow:to-spec` 入池发布器（AC 人工确认代录边界）
- design 模板 / flow-state / phase 01/11 的 REQ-ID 全链衔接

#### PR4: 一致性自审计修复 + CI 门禁
- 修复 router 与 phases/10 的 Phase 10 必跑性矛盾；flow-state 模板专家数动态化
- .version-bump.json 补录 dev-flow-to-spec
- 新增 scripts/check-doc-consistency.py 并接入 CI（版本一致/清单覆盖/预设矛盾/模板相位行四项检查）

## [2.3.0] - 2026-07-01

### v2.3.0 三大增强

#### PR1: Phase 重编号 + merge-verify 提前（⚠️ BREAKING）
- phase 08-13 重编号，让"编号 = 执行顺序"；commit 关卡仍卡 Phase 09（语义从 merge-verify 变 e2e）
- merge-verify 从 09 移到 08：先合并 + 编译验证，再跑 E2E（避免 worktree / 主工作区双重跑）
- merge-verify 瘦身：移除合并后二次 code-review 与二次 E2E（下沉到 Phase 09/10）

#### PR2: 10 角色动态专家组 + AI 领域 patterns
- 专家组 5 → 10 角色（+企业CTO / 产品经理 / devops / AI架构师 / AI应用 / AI部署）
- 动态专家选择（phase × preset × config × 改动面），新增 `helpers/expert-selector.md`
- 新增 `patterns/ai/` 4 文件（架构 / 应用 / 部署 / gates），AI 角色由 `config.ai.enabled` 控制，非 AI 项目零干扰
- 08-merge-verify 加 devops 部署可达性轻量核查

#### PR3: /dev-flow:debug 独立调试 skill
- `references/debug-best-practices.md`：SRE 排查树 / Five Whys / git bisect / 橡皮鸭 + 决策表（整合 `_common.md §error-handling-pattern` 四阶段，不重复）
- `references/debug-language-toolchain.md`：Java / Python / JS-TS / Go / Rust 工具速查
- `skills/dev-flow-debug/SKILL.md`：独立入口（无需 flow-state，不在 preset chain，任意阶段触发）

### Codex marketplace + user walkthrough skill（早期未发布改动）

#### 新增
- `.agents/plugins/marketplace.json`：支持 Codex 通过 marketplace 直接发现并安装 dev-flow
- `skills/dev-flow-user-walkthrough/`：通用用户视角走查 skill，覆盖角色旅程、按钮覆盖、UX 启发式和修复计划
- `skills/dev-flow-plugin-contribution/`：dev-flow 上游贡献流程 skill，区分通用插件改进与项目私有适配
- `.dev-flow.config.example.md` 增加 `walkthrough` 可选配置段

#### 修复
- `scripts/doctor.sh` / `doctor.ps1` 识别插件开发仓库、Claude 项目安装目录和 Codex 项目安装目录
- doctor 的项目规则路径扫描支持 `.claude/rules/<subdir>/*.md`
- doctor 不再把真实项目目录名或 worktree 目录名当作固定示例值误报
- `.gitattributes` 固定 shell 脚本为 LF，避免 WSL/bash 执行 CRLF 脚本失败

---

## [2.2.0] - 2026-06-26

### 半导体封测（OSAT）行业适配 + 框架缺陷修复

#### 框架缺陷修复（T1，通用）
- 修复 verify 阶段依赖不存在"审计应答卡片"章节的断链：design-template 新增 §14 追溯与审计可演示
- 补齐 .claude/rules/ fallback 机制：references/governance/ 新增 6 个默认规则，缺失时降级读取而非静默跳过
- 清除 .dev-flow.config.example.md 的 OSAT 项目残留（ktg-mes/osat-x/yxjs-cim/com.ktg）；doctor.sh 强化残留检测（改 FAIL）

#### 封测行业适配包（T2，可选插件）
- 新增 patterns/semicon/ 插件包（15 个 pattern：secs-gem/stdf-parser/lot-state-machine/recipe-versioning/spc-control-chart/traceability-model/async-messaging/transaction/data-integrity/online-migration/workstation-terminal/dashboard/bigdata-table/lot-trace-tree/spc-chart）
- design-template 新增封测章节（§2.5a/b 物料状态机+血缘、§2.2b 客户隔离、§4.5 追溯模型、§9b 异步接口）
- config schema 扩展：storage 多存储/sites 多基地/complexity_factors 多维路由/visualization/realtime/theme
- 新增 G7 数据完整性硬门（封测启用时）；review-audit 增数据完整性维度（第 11 维度）
- E2E slowMo 从 Iron Law 降级为 observe 模式默认值，新增性能回归模式 + WebSocket 推送断言模式
- 优先级模型增 P0-业务红线维度；防幻觉扩展至领域规则来源核实

#### 治理文档（T3）
- 新增 references/industry-osat.md（封测使用边界 + Iron Law 例外 + 落地路径）
- 新增 references/integration.md（系统集成方法论）
- learning-pipeline.md 增领域知识 vs 工程踩坑分离原则
- config 提供 DCC/封测双账号矩阵示例

> 详见 `.tmp/semicon-audit/` 审查三件套（已 gitignore，不入库）

---

## [2.1.2] - 2026-06-11

### README 同步更新 + 全量编码修复

#### 变更
- README 同步项目状态：版本徽章、目录架构图、fullstack 模块计数
- 版本历史追加 v2.1.1 / v2.1.2 条目

#### 修复
- 全量编码扫描 + 修复 12 个文件的 UTF-8 乱码（skills/dev-flow-e2e 等）
- 2 个生成的 HTML 文件删除（已 gitignore）

---

## [2.1.1] - 2026-06-11

### 技能目录 kebab-case 归一化 + 全量审计修复

#### 变更
- 13 个子 skill 目录从 Unicode U+F03A 变更为 kebab-case (dev-flow-design, 等)
- 更新所有路径引用 15 个文件
- 保留 skill 逻辑名 (name: dev-flow:design) 和 CLI 触发 (/dev-flow:design) 不变

#### 修复
- .gitignore 补全 8 条忽略规则
- plan-template.md 扩展为 14 个精确 Task
- 去重: submit-learnings 学习规则引用 learning-pipeline.md
- 去重: verify 借口表引用 _common.md §gate-verification
- fullstack-module.md 标题修正: 9 文件 → 11 文件
- review-architect.md 去 MES 硬编码
- verifiers/build.md 修复死引用
- ruoyi-error.md 补充 MySQL 对应码

---

## [2.1.0] - 2026-05-26

### 治理规则泛化（MES 项目实战经验 → 通用规则）

#### 新增
- `phases/_common.md` 新增 §completion-evidence（完成证据三列法）— 全局加载
- `phases/_common.md` 新增 §clarification-threshold（澄清阈值）— 全局加载
- `references/governance/refactor-discipline.md`（重构纪律：不留兜底默认值）
- `references/governance/feedback-lifecycle.md`（Feedback → Rules 升级路径与归档）
- `references/governance/output-paths.md`（产物输出路径规范）
- `references/governance/doc-lifecycle.md`（文档状态机与归档）
- `hooks/pre-commit`（BOM/CRLF/编码检查 + 临时文件拦截 + dev-flow 状态检查）
- Phase 01/04 Required Reading 追加 doc-lifecycle 引用
- Phase 06 Required Reading 追加 refactor-discipline 引用
- Phase 12 Required Reading 追加 feedback-lifecycle 引用
- `.dev-flow.config.example.md` 新增 `refactor_discipline` / `feedback_lifecycle` / `output_paths` 配置字段
- `scripts/doctor.sh` + `doctor.ps1` 追加 Python 依赖检测
- `scripts/install.sh` + `install.ps1` 追加 pre-commit hook 部署步骤

#### 变更
- Phase Required Reading 遵循"项目级优先 → dev-flow 内置兜底"的加载优先级
- 泛化质量标准：所有 governance 文件不含任何项目特定名词/命令/路径

---

## [2.0.2] - 2026-05-15

### E2E 方法论合并 + 阶段解耦

#### 新增
- E2E skill 消费上游产物（design/test-doc/plan）而非独立生成测试用例
- 5 个 E2E 模板从骨架升级为完整模板（spec.js 735 行、api-chain 361 行、test-plan 406 行、operations-manual 143 行、business-flow 64 行）
- e2e Phase 08 重构：8 Phase → 5 Phase + 条件分支（标准模式加载上游产物 / 独立模式分析遗留系统）
- test-doc Phase 03 新增 P0/P1/P2 分级模型、四要素 OK 判定、通用测试原则权威定义
- implement Phase 06 新增 Step 0 环境自检 Checklist（7 项）
- commit Phase 10 新增 checkpoint tag 生命周期管理
- verify Phase 08b 明确与 e2e 职责分界：复用产物、不重跑 Playwright
- `helpers/e2e-playwright-patterns.md` — 10 个 Playwright 实战模式速查

#### 变更
- E2E 从 8 Phase 精简为 5 Phase，消除与上游阶段的重复分析
- verifiers/e2e.md 内容合并至 skills/dev-flow-e2e/，verifiers 目录回归 3 个验证器

---

## [2.0.1] - 2026-05-15

### 方法论深度整合 + Full Iron Law

#### 新增
- 13 个子 skill SKILL.md 从骨架升级为完整可执行指令文档（~800 → ~2400 行）
- 精炼整合 superpowers 10 个 skill 全部方法论（TDD/并行调度/验证铁律/系统化调试等）
- `_common.md` 增强：完整 Gate Function + 4 阶段调试流程 + Rationalization Prevention
- `/dev-flow:full` Iron Law：design 交互确认 → 无人值守自动执行，不得跳过任何阶段

#### 修复
- E2E 路由顺序错误
- 冲突处理文档引用缺失
- 路径引用修正

---

## [2.0.0] - 2026-05-14

### 多平台插件 + 专家组流程

#### 新增
- Claude Code / Codex / Cursor / Gemini CLI / Copilot CLI / OpenCode 多平台入口。
- `skills/dev-flow-*` 子 skill 拆分，适配 Codex 直接读取 skill 文件的执行方式。
- Codex multi-agent 专家组说明；未启用时降级串行审查。
- PowerShell `doctor.ps1`，支持没有 Git Bash 的 Windows 用户完成体检。

#### 变更
- quick / standard / full 路由与 phase 前置条件对齐。
- 运行态学习数据统一沉淀到项目根 `.dev-flow/learnings.md` / `.dev-flow/metrics.md`。
- update 流程统一读取 `package.json` version，不再依赖不存在的 `.version`。

#### 修复
- Windows PowerShell 安装时缺少 bash 导致 doctor 直接失败的问题。
- 配置模板示例值未改但 doctor 仍显示完全通过的问题。
- E2E 配置中 `test_accounts` 顶层字段与 `config.e2e.test_accounts` 引用不一致的问题。

---

## [1.2.0] - 2026-05-10

### 通用插件化重构（Breaking Change）

#### 新增
- `.dev-flow.config.example.md`：230 行配置 schema 示例（项目通过此适配）
- `verifiers/` 目录：3 个主动验证流程（build / quality-gate / schema-preflight）
- `patterns/` 目录：6 个按 stack 启用的代码模式（mybatis / vue2-element / jdk8-compat / ruoyi-error / fullstack-module / coding-standards）
- `helpers/` 目录：3 个工具（module-nav / db-query / e2e-playwright-patterns）
- `references/` 目录：详细规则（auto-mode / learning-pipeline）
- `phases/_common.md`：消除 12 个 phase 文件的 boilerplate 重复
- `scripts/install.sh` + `install.ps1` + `doctor.sh`：一键安装 + 体检

#### 变更
- **解耦 71 处 JS-CIM 硬编码** → 配置占位符 `{{config.*}}`（11 个文件）
- SKILL.md 384 → 138 行（瘦身 64%）
- description 改为触发式（"Use when..." 关键词列表）
- 13 个项目级 L1 skill **不再外部依赖**，全部内嵌到 dev-flow 内部
- 学习机制：去除"自动修改 prompts/* 文件"行为，改为只输出建议提示

#### 移除
- Phase 10 §7.3 自动模板优化（自修改 skill 文件，安全风险）
- learnings.md 全量加载（改为按 phase 标签 Grep 匹配）

#### 修复
- 无（无功能性 bug 修复）

#### 兼容性
- ✅ 向后兼容：现有 `/dev-flow:*` 命令路由保持
- ✅ 向后兼容：flow-state 模板格式不变
- ⚠️ 项目侧需新增 `.dev-flow/config.md`（不存在则 dev-flow 启动时引导用户复制）

---

## [1.1.0] - 2026-04-XX

### Phase 自包含化

- 各 phase 自包含可执行指令，不再调用外部 skill
- 仅 e2e-test 保留为独立上游依赖

---

## [1.0.0] - 2026-XX-XX

初版发布。
