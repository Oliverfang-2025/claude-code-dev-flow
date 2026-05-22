---
owner: oneHealer
source: claude-code-dev-flow
name: full-audit-design
version: "2.0"
date: 2026-05-22
---

# Dev-Flow v2.0.2 全量审计设计

## 目标

对 claude-dev-flow 项目（v2.0.2）进行全量审计，覆盖 7 个维度，确保无遗漏、无错误。产出结构化报告，仅报告不自动修复。

## 审计方法

**Agent 并行审计**：7 个独立 Agent 各负责一个维度，并行扫描。主进程汇总后生成统一报告。

## 审计维度

| Agent | 维度 | 扫描范围 | 重点检查项 |
|-------|------|---------|-----------|
| A | Skill 一致性 | 13 个子 skill SKILL.md + 主 router + 4 个多平台入口文件（AGENTS.md / GEMINI.md / copilot-instructions.md / OpenCode） | 引用关系、步骤完整性、模板文件存在性、phase 编号连续性、preset 差异矩阵一致性、多平台入口引用有效性 |
| B | 脚本正确性 | install.sh / install.ps1 / doctor.sh / doctor.ps1 / bump-version.sh + 运行时配置（.claude/settings.json, hooks/） | 路径引用存在性、bash/ps1 功能对等矩阵、平台兼容性、幂等性、错误处理、外部依赖前置检查 |
| C | 文档准确性 | README.md、docs/ 下所有设计文档、迁移指南、state/ 说明文字 | 版本号与 package.json 一致、描述与当前功能匹配、过期引用、多处文档间同一概念定义一致性、数值声明与实际匹配 |
| D | 状态模板 | state/ 下 3 个模板 + prompts/ 下 8 个模板 + skills/dev-flow:e2e/templates/ 下 5 个 E2E 模板 | 占位符完整、字段可填充、阶段编号与当前 13 phase 一致、模板间交叉一致性（阶段表 vs 列 vs 章节一一对应） |
| E | 元数据同步 | package.json / CLAUDE.md / skills/*/SKILL.md frontmatter / .claude/settings.json / .claude-plugin/plugin.json / .codex-plugin/plugin.json / .cursor-plugin/plugin.json / gemini-extension.json | 版本号统一（对齐 .version-bump.json files 列表）、name/description 一致、插件配置正确、插件启用列表覆盖功能依赖 |
| F | Skill 内容审计 | 13 个子 skill SKILL.md 全文 | 以 description 为一级验收标准 + 正文标题结构为二级基线 + 主路由预设差异矩阵为行为一致性基线。检查步骤完整性、逻辑连贯性、产出覆盖 |
| G | 能力库审计 | verifiers/（3 文件）、patterns/（6 文件）、helpers/（3 文件）、references/（2 文件） | 引用有效性、占位符完整性、内容一致性、与子 skill 的交叉引用正确性 |

## Agent F 内容审计逻辑

1. 读取每个子 skill 的 `description` 字段 → 提取承诺的能力点（一级基线）
2. 提取正文标题结构 → 作为内容覆盖的二级基线
3. 深读 skill 内部全部内容 → 检查每个承诺是否有对应步骤/模板/输出
4. 对照主 router 的预设差异矩阵和阶段速查表 → 验证行为一致性
5. 检查步骤之间的逻辑连贯性（前置条件 → 执行 → 验证 → 产出）
6. 标记"承诺了但没实现"或"实现了但承诺里没提到"的不对称项
7. **跨 skill 通用模式扫描**：检查所有 skill 共有的基础设施（如路径解析语法、flow-state 更新模式）是否存在系统性复制错误

## 严重级别定义

| 级别 | 含义 | 示例 | 边界判定原则 |
|------|------|------|-------------|
| Critical | 会导致功能无法运行 | 引用的文件不存在、phase 编号错误导致流程中断 | 以用户首次完整走通 quick 流程为基准，任何导致首个 Phase 就失败的问题 |
| HIGH | 会导致错误结果但不崩溃 | 版本号不同步、步骤顺序错乱、preset 差异矩阵矛盾 | 影响输出正确性但不阻塞执行 |
| MEDIUM | 体验差但不影响核心功能 | 模板占位符未替换、文档描述过时但功能正常 | 用户能完成流程但可能困惑 |
| LOW | 规范性/美观性问题 | 拼写错误、格式不统一、多余空行 | 不影响任何功能或理解 |

## 每个发现项格式

```
[严重级别] 文件路径:行号 — 问题描述
  预期: 应该是什么
  实际: 当前是什么
```

## 报告输出

文件：`docs/superpowers/specs/2026-05-22-full-audit-report.md`

结构：
1. **总览** — 按严重级别排序的发现项汇总表（Critical → HIGH → MEDIUM → LOW）
2. **按维度展开** — 7 个维度各自的详细发现
3. **交叉问题** — 主进程二次检查发现的跨维度问题
4. **修复验收门槛** — 上生产前必须满足：全部 Critical 和 HIGH 修复完成

## 用户选择

- 审计范围：全部 7 个维度
- 报告格式：先按严重级别总览，再按维度展开
- 修复方式：仅报告，不自动修复
- 上生产门槛：全部 Critical + HIGH 修复完成
