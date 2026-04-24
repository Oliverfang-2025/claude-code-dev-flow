# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
