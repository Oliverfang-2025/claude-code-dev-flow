# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.1] - 2026-04-24

### Fixed
- **修复 `/dev-flow:design` 报 "Unknown command" 的问题**：Skills 不支持冒号子命令注册，需要通过 `.claude/commands/dev-flow/` 下的 command 文件注册为 slash command
- 新增 13 个 command 入口文件（`commands/` 目录），注册所有 `/dev-flow:*` 子命令
- 安装脚本（install.sh / install.ps1）增加 commands 目录安装逻辑

### Changed
- **SKILL.md 增强「阶段速查」**：每个阶段展示做什么/输入/产出/能否独立使用 6 列信息
- **SKILL.md 新增「典型使用场景」**：直接告诉用户只想 review / 只想 E2E 等场景该用哪个命令
- **SKILL.md 新增「无参调用行为」**：`/dev-flow` 不带参数时展示进度概览或可用操作提示
- **执行流程增加「无参检测」**：无参数时执行帮助展示后结束，不报错

### 技术背景

Claude Code 中，冒号子命令（如 `/git:commit-work`）是通过 `.claude/commands/{namespace}/{name}.md` 文件注册的，不是通过 `.claude/skills/` 目录。dev-flow 之前只注册了 skill（`.claude/skills/dev-flow/SKILL.md`），没有注册 commands，导致所有 `/dev-flow:*` 命令都无法识别。

修复方案：在 `commands/` 目录下为每个阶段创建薄壳 command 文件，指向 skill 的 phase 文件执行。安装脚本同步更新，将 commands 文件安装到 `.claude/commands/dev-flow/`。

## [1.0.0] - 2026-04-24

### Added
- 10 阶段开发全流程编排 (design → review → test-doc → plan → worktree → implement → code-review → e2e → merge-verify → commit)
- 设计文档模板（整合软件需求文档 8 大要点 + 线框图 + 变更影响分析 + 测试验收）
- 测试文档模板（正常/异常/边界/链路全覆盖 + DB 验证 SQL）
- 实施计划模板（P0/P1/P2 优先级 + 2-5 分钟粒度任务）
- 4 专家并行 Review（架构师 + 后端 + 前端 + 数据库）
- 自动 + 手动双模式 Review 触发
- flow-state 状态追踪文件
- 安装脚本（install.sh + install.ps1）
- npm 包支持 (npx claude-dev-flow install)
