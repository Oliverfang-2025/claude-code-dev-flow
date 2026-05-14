# CHANGELOG

## [2.0.0] - 2026-05-14

### 多平台插件 + 专家组流程

#### 新增
- Claude Code / Codex / Cursor / Gemini CLI / Copilot CLI / OpenCode 多平台入口。
- `skills/dev-flow:*` 子 skill 拆分，适配 Codex 直接读取 skill 文件的执行方式。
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
- `verifiers/` 目录：4 个主动验证流程（build / quality-gate / schema-preflight / e2e）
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
