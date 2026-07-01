# Dev-Flow — 从设计到提交的开发全流程编排

13 阶段自动化开发工作流：设计 → 评审 → 测试文档 → 计划 → worktree → 实现 → 代码审查 → E2E → 验证 → 合并验证 → 提交 → 更新 → 学习提交。

**快速开始**：
- 新手起步 / 小功能 (1-3 文件)：`/dev-flow:quick`（quick/lite，仍含 design + plan + worktree）
- 标准功能 (4-15 文件)：`/dev-flow:standard`
- 大型功能 (16+ 文件)：`/dev-flow:full`（建议跑通过 quick/standard 后使用）
- 查看进度：`/dev-flow`
- 调试任意 bug：`/dev-flow:debug`（独立工具，无需走主流程；根因调查 + SRE排查树/Five Whys/git bisect + 5语言工具链）

@./skills/using-dev-flow/SKILL.md
