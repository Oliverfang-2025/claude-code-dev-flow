# Dev-Flow v2.0.2 全量审计报告

> 审计日期：2026-05-22
> 审计范围：7 维度并行审计（Agent A 因 API 限制失败，其余 6 Agent 成功；Agent F 覆盖了 Agent A 的核心检查范围）
> 项目版本：2.0.2
> 修复轮次：第 1 轮专家评审修复后审计

---

## 一、总览：按严重级别排序

### 严重级别分布

| 级别 | 数量 | 来源分布 |
|------|------|---------|
| Critical | 0 | — |
| HIGH | **7** | B:1 / C:1 / D:4 / F:4（去重后 7 项） |
| MEDIUM | **17** | B:5 / C:3 / D:6 / F:4（去重后 17 项） |
| LOW | **13** | B:5 / C:3 / D:3 / E:3 / G:1（去重后 13 项） |
| INFO | 1 | B:1 |

### 所有发现项汇总表

| # | 级别 | 维度 | 文件 | 问题简述 |
|---|------|------|------|---------|
| H1 | HIGH | F | review + code-review SKILL.md | **Standard 预设专家数量系统性不一致**：Router 说 4 专家，skill 正文说 2-3 专家，merge-verify 说 4 专家，三处互不统一 |
| H2 | HIGH | D | e2e/templates/api-chain.spec.js.tmpl:51,54 | 引用不存在的 config 字段（backend_url、test_accounts.admin_user/admin_pass） |
| H3 | HIGH | D | e2e/templates/api-chain.spec.js.tmpl:106,111 | 引用不存在的 config.db 独立字段（host/user/name/password），config 只有 conn_string |
| H4 | HIGH | D | e2e/templates/api-chain.spec.js.tmpl:68-69 | **重复赋值代码 Bug**：第 68 行缺少 await，第 69 行重复定义 |
| H5 | HIGH | F | update SKILL.md | doctor 路径硬编码 `.claude/skills/dev-flow/`，非 Claude Code 平台找不到文件 |
| H6 | HIGH | G | helpers/db-query.md:16 | conn_string 模板重复 `host=` 前缀，导致 psql 连接失败 |
| H7 | HIGH | C | README.md:181 | 架构树 verifiers/ 错误列出已删除的 e2e |
| M1 | MEDIUM | F | implement + commit SKILL.md | 执行顺序硬编码 Java 技术栈（Domain→Mapper→Service→Controller），与"不绑定技术栈"声明矛盾 |
| M2 | MEDIUM | F | submit-learnings SKILL.md | 缺少 update-flow-state 动作（Phase 12 是 flow 链一部分） |
| M3 | MEDIUM | F | update SKILL.md | 无 flow-state 时 skill_base 无法读取，缺少 fallback |
| M4 | MEDIUM | D | state/learnings.md:6 | 写"Phase 10 完成后更新"，实际应为 Phase 12 |
| M5 | MEDIUM | D | state/learnings.md:11 | Review 章节标题写"Phase 02-07"，将非 Review 阶段归入 |
| M6 | MEDIUM | D | state/learnings.md | 缺少 Phase 03/04/05/06 独立经验章节（尤其是 Phase 06 实现） |
| M7 | MEDIUM | D | state/learnings.md | 缺少 Phase 08b (verify) 经验章节 |
| M8 | MEDIUM | D | e2e/templates/api-chain.spec.js.tmpl:106 | DB 查询硬编码 psql，MySQL 项目会生成无效命令 |
| M9 | MEDIUM | D | state/flow-state.md:29 | env_check 是对象而非命令字符串，直接替换输出 `[object Object]` |
| M10 | MEDIUM | C | README.md:312-319 | 质量门控章节硬门数量（4）与摘要行（5）不一致 |
| M11 | MEDIUM | C | README.md:135 | quick 预设跳过描述不完整（漏了 review 和 test-doc） |
| M12 | MEDIUM | C | 多平台设计文档:53 | .opencode/plugins/dev-flow.js 不存在 |
| M13 | MEDIUM | B | install.ps1:45 | 缺少版本号提取和显示（install.sh 有） |
| M14 | MEDIUM | B | doctor.sh vs doctor.ps1 | SKILL.md 路径检查不一致（sh 只查一个路径，ps1 查两个） |
| M15 | MEDIUM | B | bump-version.sh | 无对应 bump-version.ps1，Windows 用户无法原生运行 |
| M16 | MEDIUM | B | install.sh:8 | 缺少 `set -o pipefail`，管道错误被静默吞掉 |
| M17 | MEDIUM | B | install.sh:39 | `cd -` 不可靠，应使用子 shell |
| L1 | LOW | E | .version-bump.json | 13 个子 skill SKILL.md 未纳入版本同步清单 |
| L2 | LOW | E | 各 plugin.json | description 措辞不完全一致 |
| L3 | LOW | E | skills/dev-flow/SKILL.md:4 | name 字段引号格式与其他子 skill 不一致 |
| L4 | LOW | B | doctor.sh | 无外部命令依赖前置检查 |
| L5 | LOW | B | install.sh:30-31 | 非 TTY 环境下 read 会崩溃 |
| L6 | LOW | B | package.json:6-9 | 缺少 doctor-win npm script |
| L7 | LOW | B | install.sh + install.ps1 | .gitignore 注释行可能重复追加 |
| L8 | LOW | D | state/learnings.md:6 | "禁止手动编辑"与迁移指南冲突 |
| L9 | LOW | D | state/flow-state.md:120-134 | Phase 8b 编号打破数字递增规律 |
| L10 | LOW | D | prompts/plan-template.md:30 | vue_* 通配符占位符无法解析 |
| L11 | LOW | C | v2.0 设计文档 | 整篇设计方案描述的架构与实际完全不同 |
| L12 | LOW | C | 多平台设计文档 | assets/ 目录和 codex/ 目录不存在 |
| L13 | LOW | G | references/learning-pipeline.md | 版本号引用 v1.1/v1.2，当前已到 v2.0.2 |

---

## 二、按维度展开

### Agent B：脚本正确性（1 HIGH / 5 MEDIUM / 5 LOW）

**核心发现：**
- install.ps1 克隆后不显示版本号（install.sh 有）
- doctor.sh/ps1 的 SKILL.md 检查路径不一致
- bump-version.sh 无 Windows 对应脚本
- install.sh 缺少 `pipefail` 和子 shell 用法

### Agent C：文档准确性（1 HIGH / 3 MEDIUM / 3 LOW）

**核心发现：**
- README 架构树 verifiers/ 列了已删除的 e2e（HIGH）
- README 质量门控硬门数量（4）与摘要（5）矛盾
- quick 预设跳过描述漏了 review 和 test-doc
- 多平台设计文档引用了不存在的文件路径

### Agent D：状态模板（4 HIGH / 6 MEDIUM / 3 LOW）

**核心发现：**
- e2e api-chain 模板有**代码级 Bug**（重复赋值、缺少 await）（HIGH）
- e2e api-chain 模板引用**不存在的 config 字段**（HIGH）
- learnings.md Phase 编号/章节划分多处不准确
- api-chain 模板 DB 查询硬编码 psql

### Agent E：元数据同步（3 LOW）

**核心发现：**
- 所有版本号均为 "2.0.2"，**版本号同步无问题**
- .version-bump.json 遗漏 13 个子 skill（未来 bump 时会被漏掉）
- 各平台 description 措辞有差异但语义一致

### Agent F：Skill 内容深度审计（4 HIGH / 4 MEDIUM）

**核心发现：**
- **Standard 预设专家数量是系统性不一致**：Router/review/code-review/merge-verify 四处说法不同
- update skill doctor 路径硬编码
- implement + commit 技术栈执行顺序硬编码
- submit-learnings 缺少 flow-state 更新

**逐 Skill 内容质量评分：**

| Skill | 质量评级 | 能否上生产 |
|-------|---------|-----------|
| dev-flow:design | 优秀 | 可以 |
| dev-flow:review | 良好 | 修复专家数量后可以 |
| dev-flow:test-doc | 优秀 | 可以 |
| dev-flow:plan | 良好 | 可以 |
| dev-flow:worktree | 优秀 | 可以 |
| dev-flow:implement | 良好 | 修复技术栈硬编码后可以 |
| dev-flow:code-review | 良好 | 修复专家数量后可以 |
| dev-flow:e2e | 良好 | 修复 section 引用后可以 |
| dev-flow:verify | 良好 | 可以 |
| dev-flow:merge-verify | 良好 | 修复专家数量后可以 |
| dev-flow:commit | 良好 | 修复技术栈硬编码后可以 |
| dev-flow:update | 良好 | 修复路径硬编码后可以 |
| dev-flow:submit-learnings | 良好 | 修复 flow-state 更新后可以 |

### Agent G：能力库审计（1 HIGH / 1 MEDIUM / 1 LOW）

**核心发现：**
- helpers/db-query.md conn_string 拼接导致 host= 重复（HIGH）
- fullstack-module.md 标题写"9 文件"实际有 11 行
- learning-pipeline.md 版本号引用过时

---

## 三、交叉问题

### 1. Standard 预设专家数量（跨 Agent C + F + 主 Router）

三处定义互相矛盾：
- **Router**（skills/dev-flow/SKILL.md）："1 轮 4 专家并行"
- **review + code-review skill** 正文："2-3 views"
- **merge-verify skill** 正文："1 轮 4 专家"

**建议：以 Router 为权威定义（4 专家），修改 review 和 code-review 正文对齐。**

### 2. 技术栈硬编码（跨 Agent F + Router 声明）

implement 和 commit 的 "Domain → Mapper → Service → Controller" 是 Java/MyBatis 特有分层，与 Router 声明的"不绑定技术栈"矛盾。

**建议：改为 `{{config.stack.layer_order}}` 占位符驱动，或标注为默认示例。**

### 3. 质量门控定义一致性（跨 Agent C + D）

README 质量门控章节列出 4 硬门，但摘要行说 5 硬门，flow-state 模板有 5 硬门。

**建议：统一为 5 硬门（G1-G5）+ 1 软门（G6），以 flow-state 为准。**

---

## 四、修复验收门槛

上生产前必须满足：

| 门槛 | 状态 |
|------|------|
| 全部 HIGH（7 项）修复完成 | 待修复 |
| 全部 MEDIUM（17 项）修复完成 | 待修复 |
| 修复后增量审计通过 | 待执行 |
