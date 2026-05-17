# Dev-Flow v1.x → v2.0 迁移指南

> 本文档面向团队成员，指导从 dev-flow 旧版本（v1.0 ~ v1.2.0）升级到 v2.0。
> 覆盖：安装方式切换、数据增量合并去重、旧版清理、验证确认。
> **预计耗时：15-30 分钟**（含备份、合并、验证）。
> 最后更新：2026-05-14

---

## 前置知识

> 如果已熟悉 dev-flow 和 Claude Code 插件机制，可跳过本节。

| 概念 | 说明 |
|------|------|
| **plugin** | Claude Code 的扩展机制，安装后增加新的 skill（能力）。通过 `/plugin install` 或 `git clone` 安装 |
| **`.dev-flow/`** | 项目根目录下的运行时数据目录，存放配置、经验、度量、流程状态 |
| **`.claude/skills/`** | v1.x 的插件安装目录；v2.0 改用 plugin 机制后不再需要此目录 |
| **flow-state** | 记录当前开发流程进度的状态文件，每个 flow-id 一个文件 |
| **learnings** | dev-flow 积累的执行经验（踩坑记录、失败模式、预防措施） |
| **metrics** | 每次完整流程的执行数据（耗时、轮次、状态） |

> **环境要求**：本文档中的 bash 命令需要在 **Git Bash**（Windows 自带）或 **WSL** 中执行。每条命令后附有 PowerShell 等效写法。

---

## 1. 版本差异一览

| 维度 | v1.x（旧版） | v2.0（新版） |
|------|-------------|-------------|
| **安装方式** | `git clone` 到 `.claude/skills/dev-flow/` | `/plugin install dev-flow@onehealer-dev-flow` |
| **配置文件** | `.dev-flow/config.md` | 不变 |
| **经验数据** | `.claude/skills/dev-flow/state/learnings.md` | `.dev-flow/learnings.md`（项目根目录） |
| **度量数据** | `.claude/skills/dev-flow/state/metrics.md` | `.dev-flow/metrics.md`（项目根目录） |
| **流程状态** | `.claude/skills/dev-flow/state/flow-state.md`（单文件模板） | `PLAN/{flow-id}-flow-state.md`（由 config.paths.plan_dir 控制） |
| **子 skill** | 无（单 SKILL.md） | 13 个独立子 skill（`dev-flow:design` 等） |
| **平台支持** | Claude Code | Claude Code / Codex / Cursor / Gemini CLI / Copilot CLI / OpenCode |
| **预设路由** | 无 | quick(S) / standard(M) / full(L) 三档自动编排 |
| **自动链接** | 每阶段手动触发下一阶段 | 阶段完成自动建议下一阶段（按 preset 路由） |

**核心变化**：v2.0 将项目运行时数据（learnings / metrics）从插件目录迁出到项目根 `.dev-flow/`，使数据与插件代码分离。插件通过 `/plugin install` 安装，升级时不会覆盖项目数据。

---

## 2. 迁移前检查清单

在开始迁移前，确认以下事项：

- [ ] **当前无活跃流程**：检查是否有未完成的 dev-flow 流程（flow-state 中有 pending 状态的 phase）
- [ ] **已提交所有代码**：确保当前工作区干净（`git status --short` 无未提交变更）
- [ ] **记录旧版信息**：执行以下命令留档

```bash
# 记录旧版 commit SHA（用于回滚）
pushd .claude/skills/dev-flow && git log --oneline -5; popd

# 记录旧版数据文件位置和大小
ls -la .claude/skills/dev-flow/state/
```
```powershell
# PowerShell 等效
Push-Location .claude\skills\dev-flow; git log --oneline -5; Pop-Location
Get-ChildItem .claude\skills\dev-flow\state\ | Format-Table Name,Length,LastWriteTime
```

- [ ] **备份旧版数据**（强烈建议）

```bash
# 备份到项目内安全位置（不会被 git 跟踪，因为 .dev-flow/learnings.md 在 .gitignore 中）
mkdir -p .dev-flow
cp .claude/skills/dev-flow/state/learnings.md .dev-flow/v1-learnings-backup.md
cp .claude/skills/dev-flow/state/metrics.md .dev-flow/v1-metrics-backup.md
```
```powershell
# PowerShell 等效
New-Item -ItemType Directory -Force -Path .dev-flow | Out-Null
Copy-Item .claude\skills\dev-flow\state\learnings.md .dev-flow\v1-learnings-backup.md
Copy-Item .claude\skills\dev-flow\state\metrics.md .dev-flow\v1-metrics-backup.md
```

---

## 3. 迁移步骤

### Step 1：安装 v2.0 插件

**方式 A：插件市场安装（推荐）**

在 Claude Code 会话中输入以下命令：

```
/plugin add-marketplace git https://gitee.com/oneHealer/claude-code-dev-flow.git
/plugin install dev-flow@onehealer-dev-flow
```

安装后重启 Claude Code 会话。

> 注意：以上是 Claude Code 中的斜杠命令（以 `/` 开头），在 Claude Code 对话框中直接输入即可。

**方式 B：传统 clone 安装**

如果无法使用插件市场（网络限制等）：

```bash
# 默认 clone main 分支即为 v2.0
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git .claude/skills/dev-flow
```

功能完全一致，只是后续升级需手动 `git pull`。此时 `.claude/skills/dev-flow/` 就是 v2.0，**后续不要删除此目录**。

### Step 2：确认 .dev-flow/config.md 存在

v1.x 已有此文件则无需操作。如果是全新安装：

```bash
mkdir -p .dev-flow
cp .claude/skills/dev-flow/.dev-flow.config.example.md .dev-flow/config.md
# 编辑 config.md，填入项目实际值
```

> 如果通过 plugin 方式安装（方式 A），配置模板在 plugin cache 目录中。可从仓库直接下载：
> ```bash
> curl -sL https://gitee.com/oneHealer/claude-code-dev-flow/raw/main/.dev-flow.config.example.md -o .dev-flow/config.md
> ```

### Step 3：迁移经验数据（learnings.md）

**这是最关键的步骤**。v1.x 的经验数据位于：
```
.claude/skills/dev-flow/state/learnings.md
```
需要迁移到：
```
.dev-flow/learnings.md
```

先检查目标文件是否已存在：

```bash
test -f .dev-flow/learnings.md && echo "EXISTS" || echo "NOT_EXISTS"
```
```powershell
# PowerShell
Test-Path .dev-flow\learnings.md
```

#### 3a. 如果 `.dev-flow/learnings.md` 不存在

直接复制：

```bash
cp .claude/skills/dev-flow/state/learnings.md .dev-flow/learnings.md
```
```powershell
Copy-Item .claude\skills\dev-flow\state\learnings.md .dev-flow\learnings.md
```

#### 3b. 如果 `.dev-flow/learnings.md` 已存在

需要**增量去重合并**。有两种方式：

**方式 A：Claude Code 辅助合并（推荐）**

在 Claude Code 中说：

```
请将 .claude/skills/dev-flow/state/learnings.md 中的经验增量合并到 .dev-flow/learnings.md，
要求去重（相同或高度相似的条目只保留一条），保留较详细的版本。
合并完成后请显示：新增了多少条、跳过了多少条重复。
```

Claude 会自动：
1. 读取两个文件，逐条比对
2. 按内容相似度匹配（相同日期+相似描述 → 视为重复）
3. 保留更详细的版本
4. 追加新条目到 `.dev-flow/learnings.md`
5. 报告新增/跳过数量

**方式 B：手动合并**

1. 对比两个文件，找出旧版中有但新版中没有的条目
2. 手动复制新增条目到 `.dev-flow/learnings.md` 对应的章节
3. 跳过已存在的条目

#### 3c. flow-state 中可能还有未提取的经验

v1.x 的 flow-state 可能存在于两个位置：
1. `.claude/skills/dev-flow/state/flow-state.md`（旧版单文件模板）
2. `PLAN/` 目录下的 `*-flow-state.md`（各 flow 流程的状态文件）

检查是否有包含 Learnings 数据的 flow-state：

```bash
# 递归搜索 PLAN/ 目录下所有 flow-state 文件
grep -rl "Learnings" PLAN/ --include="*-flow-state.md" 2>/dev/null

# 也检查旧版单文件
test -f .claude/skills/dev-flow/state/flow-state.md && grep "Learnings" .claude/skills/dev-flow/state/flow-state.md
```

如果有，需要在 Claude Code 中说：

```
请读取 PLAN/ 目录下的 flow-state 文件（以及 .claude/skills/dev-flow/state/flow-state.md），
将其中的 Learnings 条目增量合并到 .dev-flow/learnings.md，要求去重。
合并完成后请显示：新增了多少条、跳过了多少条重复。
```

#### 3d. 其他可能的经验数据源

如果你的项目使用了 Codex CLI，经验数据还可能在以下位置：

```bash
# Codex 适配路径
ls -la ai-config/shared/skills/dev-flow/base/state/learnings.md 2>/dev/null
```

如果存在，同样用 Claude Code 辅助合并到 `.dev-flow/learnings.md`。

### Step 4：迁移度量数据（metrics.md）

类似 learnings.md 的迁移：

```bash
# 检查是否已存在
test -f .dev-flow/metrics.md && echo "EXISTS" || echo "NOT_EXISTS"

# 如果不存在，直接复制
cp .claude/skills/dev-flow/state/metrics.md .dev-flow/metrics.md
```

如果已存在，需要在 Claude Code 中增量合并：

```
请将 .claude/skills/dev-flow/state/metrics.md 中的执行记录
增量合并到 .dev-flow/metrics.md 的"执行记录"表中，
按 flow-id 去重（已有则跳过）。
合并完成后请显示新增了哪些 flow-id 的记录。
```

### Step 5：运行体检

根据安装方式选择体检命令：

```bash
# 方式 A（plugin 安装）：体检脚本在 plugin cache 中，路径因系统而异
# 最简单的方式是让 Claude Code 运行：
#   请运行 dev-flow 的 doctor 体检脚本

# 方式 B（clone 安装）：
bash .claude/skills/dev-flow/scripts/doctor.sh
```
```powershell
# PowerShell（clone 安装方式）
& .\.claude\skills\dev-flow\scripts\doctor.ps1
```

预期输出：

```
OK   .dev-flow/config.md exists
OK   project.name configured
OK   stack.language configured
OK   build.backend_full configured
OK   paths.plan_dir configured
WARN config still contains example values (ktg-mes/my-project/etc.); edit .dev-flow/config.md for your project
Doctor passed with warnings.
```

> **注意**：doctor 的 SKILL.md 检查项在 plugin 安装方式下可能报 WARN（因为 plugin cache 路径不同），这是正常的。只要 config.md 相关的检查通过即可。

### Step 6：验证 v2.0 可用

在 Claude Code 中输入：

```
/dev-flow
```

应显示类似以下内容：

```
Dev-Flow — 从设计到提交的开发全流程编排

快速开始：
  /dev-flow:quick      # S 级 (1-3 文件)
  /dev-flow:standard   # M 级 (4-15 文件)
  /dev-flow:full       # L 级 (16+ 文件)
```

如果看到 **quick/standard/full 三档预设**，说明 v2.0 已生效。如果只看到单一入口无预设选项，说明仍加载的是旧版。

---

## 4. 增量去重合并详细说明

### 4.1 为什么要去重

v1.x 的 learnings 数据可能存在于多个位置：

| 数据源 | 路径 | 说明 |
|--------|------|------|
| 旧版主文件 | `.claude/skills/dev-flow/state/learnings.md` | v1.x 的标准经验库 |
| flow-state 内嵌 | `PLAN/**/*-flow-state.md` 的 Learnings 表 | 每个 flow 流程中的现场经验 |
| Codex 适配 | `ai-config/shared/skills/dev-flow/base/state/learnings.md` | Codex CLI 使用的经验库 |
| v2.0 主文件 | `.dev-flow/learnings.md` | v2.0 的标准经验库 |

如果多次迁移或跨版本使用过，同一经验可能在多个位置出现。去重确保每条经验只保留一份。

### 4.2 去重规则

| 规则 | 说明 |
|------|------|
| **相同日期 + 相似描述** | 同一天、描述核心内容相同的条目视为重复 |
| **保留更详细版本** | 重复条目中，保留描述更完整、预防措施更具体的版本 |
| **不修改已有条目** | 已在目标文件中的条目，只追加不覆盖 |
| **保留来源标记** | 合并后的条目保留原始日期和 flow-id 关联 |

**列映射说明**：flow-state 的 Learnings 表是 5 列（`| Phase | 日期 | 经验 | 触发 | 预防 |`），而 learnings.md 的格式因 Phase 章节而异（如 Design 是 4 列 `| 日期 | 经验描述 | 触发场景 | 预防措施 |`，Review 是 5 列 `| 日期 | 问题类别 | 典型问题 | 出现次数 | 建议预防方式 |`）。合并时，flow-state 的 `Phase` 列用于定位目标章节，`经验` 对应 `经验描述`/`问题类别` 等，`触发` 对应 `触发场景`，`预防` 对应 `预防措施`。

> **注意**：v1.x 中的"模板优化建议（待用户提 PR）"章节在 v2.0 模板中更名为"模板优化记录"，合并时将旧版建议追加到新版对应位置即可。

### 4.3 合并后数据格式

v2.0 的 learnings.md 保持与 v1.x 相同的 Markdown 表格格式，按 Phase 分章节。v2.0 模板初始只有 5 个 Phase 章节，但**运行中会自动新增更多章节**（如 Test/Plan/Worktree/Code Review/Smoke Test/User-Walkthrough 等），这些章节都应保留，不要删除。

### 4.4 去重合并示例

**源文件条目（旧版 flow-state 中，5 列格式）：**
```
| 08 | 2026-05-13 | 冗余存储 | 晶圆模块采用冗余名称存储 | 20260513_01 |
```

**目标文件已有条目（v2.0 learnings.md，知识同步记录表，4 列格式）：**
```
| 2026-05-13 | 冗余存储 | 晶圆模块采用冗余名称存储（area_name/location_name已存在），新增name列后Service层注入WmWarehouseMapper做回填 | 20260513_01 |
```

**结果**：跳过，因为目标文件已有相同日期和相似内容的条目，且描述更详细。

---

## 5. 清理旧版安装

数据迁移确认无误后，可以清理旧版文件。

### 5.1 需要清理的目录

| 目录 | 说明 | 操作 |
|------|------|------|
| `.claude/skills/dev-flow/` | 旧版 clone 安装目录 | 删除（**仅限** plugin 方式安装 v2.0 时） |
| `.claude/skills/dev-flow/state/` | 旧版数据文件 | 已迁移到 `.dev-flow/`，可随上条一起删除 |

### 5.2 清理前检测

```bash
# 检测 v2.0 是否已通过 plugin 安装
# 如果能找到 plugin 目录中的 dev-flow，说明 plugin 安装成功
find "$HOME/.claude/plugins" -name "plugin.json" -path "*dev-flow*" 2>/dev/null | head -1
```
```powershell
# PowerShell
Get-ChildItem -Path "$env:USERPROFILE\.claude\plugins" -Recurse -Filter "plugin.json" |
  Where-Object { $_.FullName -match "dev-flow" } | Select-Object -First 1 -ExpandProperty FullName
```

- 如果找到 plugin 路径 → 说明 v2.0 已通过 plugin 安装，**可以安全删除**旧版目录
- 如果没找到 → 你可能使用的是 clone 方式安装 v2.0，**不要删除** `.claude/skills/dev-flow/`

### 5.3 清理命令

```bash
# 确认 plugin 安装后再执行
rm -rf .claude/skills/dev-flow/
```
```powershell
# PowerShell
Remove-Item -Recurse -Force .claude\skills\dev-flow\
```

> **安全提示**：`.claude/skills/dev-flow/` 是本地安装目录（通常在 `.gitignore` 中），每个开发者独立管理，不会影响其他团队成员。

### 5.4 清理后验证

在 Claude Code 中执行：

```
/dev-flow
```

如果仍然显示 quick/standard/full 三档预设，说明清理成功，v2.0 通过 plugin 正常工作。

---

## 6. 数据完整性验证

迁移完成后，执行以下检查确认数据完整。

### 6.1 经验条目数量

```bash
# 统计所有表格数据行（含知识同步记录等）
grep -cE '^\| [0-9]{4}-' .dev-flow/learnings.md
```

对比迁移前后的条目数：
- 迁移后 ≥ 迁移前（新条目来自 flow-state 提取）
- 去重后条目数 = 旧版条目 + flow-state 新条目 - 重复条目

### 6.2 度量记录数量

```bash
# 统计度量记录数（flow-id 格式如 20260508_04）
grep -cE '^\| 20260' .dev-flow/metrics.md
```

确认所有 flow-id 的执行记录都已迁移。

### 6.3 v2.0 功能验证

在 Claude Code 中输入：

```
/dev-flow
```

确认显示 quick/standard/full 三档预设，无报错。

---

## 7. 常见问题

### Q1：旧版 `.claude/skills/dev-flow/` 和 v2.0 plugin 能共存吗？

**可以短暂共存**，但会产生冲突：
- `/dev-flow` 命令可能触发旧版逻辑（单一入口，无三档预设）
- phase 自动链接可能指向错误版本的文件
- 建议安装 v2.0 后立即完成数据迁移并清理旧版

### Q2：迁移后旧版的 learnings 数据会丢失吗？

**不会**。迁移是复制 + 增量合并，不删除源文件。只有在 Section 5（清理旧版安装）确认数据完整后才会删除旧版目录。

### Q3：如果迁移中途出错怎么办？

恢复备份：

```bash
cp .dev-flow/v1-learnings-backup.md .claude/skills/dev-flow/state/learnings.md
cp .dev-flow/v1-metrics-backup.md .claude/skills/dev-flow/state/metrics.md
```

### Q4：项目级自定义（如规则文件）需要迁移吗？

**不需要**。`.claude/rules/` 下的项目级规则文件不受影响，v2.0 的 config.md 中 `project_rules` 配置继续引用它们。

### Q5：团队成员各自有独立的 learnings，如何合并？

每个人的 `.dev-flow/learnings.md` 是项目本地的（通常在 `.gitignore` 中），每个开发者独立管理。如果需要团队共享经验：
1. 由一名成员汇总所有人的 learnings
2. 用 Claude Code 辅助增量去重合并
3. 将合并后的文件通过 PR 或共享文件分发给团队

后续可通过 team-learnings 插件实现自动化共享（规划中）。

### Q6：config.md 需要修改吗？

**通常不需要**。v2.0 的 config.md 格式与 v1.x 兼容。如果 doctor 检查通过，说明配置有效。

### Q7：doctor 检查失败了怎么办？

检查失败通常是因为 config.md 中的 YAML 格式问题：
- 确认文件以 `---` 开头和结尾（YAML frontmatter）
- 检查缩进是否一致（用空格，不要用 Tab）
- 如果 doctor 找不到 SKILL.md（plugin 安装方式），这是正常的 WARN，可忽略

### Q8：plugin install 失败怎么办？

如果 `/plugin install` 命令失败：
1. 确认 Claude Code 版本是否支持插件市场
2. 改用方式 B（clone 安装），功能完全一致
3. 如有网络问题，可手动下载仓库 zip 解压到 `.claude/skills/dev-flow/`

---

## 8. 回滚方案

如果迁移后发现问题需要回退到 v1.x，分两种情况：

### 情况 A：旧版目录还在（只做了数据迁移，还没清理）

```bash
# 1. 恢复旧版数据
cp .dev-flow/v1-learnings-backup.md .claude/skills/dev-flow/state/learnings.md
cp .dev-flow/v1-metrics-backup.md .claude/skills/dev-flow/state/metrics.md

# 2. 卸载 v2.0 plugin（在 Claude Code 中）
# /plugin uninstall dev-flow
```

### 情况 B：旧版目录已删除

```bash
# 1. 重新 clone 并切到旧版 commit
git clone https://gitee.com/oneHealer/claude-code-dev-flow.git .claude/skills/dev-flow
pushd .claude/skills/dev-flow && git checkout <之前记录的 commit SHA>; popd

# 2. 恢复数据文件
cp .dev-flow/v1-learnings-backup.md .claude/skills/dev-flow/state/learnings.md
cp .dev-flow/v1-metrics-backup.md .claude/skills/dev-flow/state/metrics.md

# 3. 卸载 v2.0 plugin（在 Claude Code 中）
# /plugin uninstall dev-flow
```

---

## 9. 迁移检查总表

完成所有步骤后，逐项确认：

- [ ] v2.0 已安装（plugin 或 clone）
- [ ] `.dev-flow/config.md` 存在且 doctor 通过（SKILL.md WARN 可忽略）
- [ ] `.dev-flow/learnings.md` 已迁移，条目数 ≥ 旧版
- [ ] `.dev-flow/metrics.md` 已迁移，执行记录数 ≥ 旧版
- [ ] flow-state 中的未提取经验已合并
- [ ] `/dev-flow` 命令显示 quick/standard/full 三档预设
- [ ] 旧版安装目录已清理（仅限 plugin 安装方式；clone 方式保留）
- [ ] 旧版数据备份已保存在 `.dev-flow/v1-*-backup.md`（至少保留 7 天）

---

## 附录 A：文件路径对照表

| 数据类型 | v1.x 路径 | v2.0 路径 |
|---------|----------|----------|
| 插件代码 | `.claude/skills/dev-flow/` | plugin cache（自动管理） |
| 项目配置 | `.dev-flow/config.md` | `.dev-flow/config.md`（不变） |
| 经验数据 | `.claude/skills/dev-flow/state/learnings.md` | `.dev-flow/learnings.md` |
| 度量数据 | `.claude/skills/dev-flow/state/metrics.md` | `.dev-flow/metrics.md` |
| 流程状态（模板） | `.claude/skills/dev-flow/state/flow-state.md` | 不迁移（v2.0 使用新模板） |
| 流程状态（实际） | `PLAN/{flow-id}-flow-state.md` | `PLAN/{flow-id}-flow-state.md`（不变，由 config.paths.plan_dir 控制） |
| 设计文档 | `PLAN/` | `PLAN/`（不变） |
| 项目规则 | `.claude/rules/` | `.claude/rules/`（不变） |
| Codex 适配 | `ai-config/shared/skills/dev-flow/base/state/learnings.md` | 同 v1.x 路径（如果存在也需合并） |

## 附录 B：迁移命令速查

```bash
# === 备份 ===
mkdir -p .dev-flow
cp .claude/skills/dev-flow/state/learnings.md .dev-flow/v1-learnings-backup.md
cp .claude/skills/dev-flow/state/metrics.md .dev-flow/v1-metrics-backup.md

# === 安装 v2.0（在 Claude Code 中） ===
# /plugin add-marketplace git https://gitee.com/oneHealer/claude-code-dev-flow.git
# /plugin install dev-flow@onehealer-dev-flow

# === 数据迁移（learnings 不存在时） ===
cp .claude/skills/dev-flow/state/learnings.md .dev-flow/learnings.md
cp .claude/skills/dev-flow/state/metrics.md .dev-flow/metrics.md

# === 数据迁移（learnings 已存在时 — 在 Claude Code 中） ===
# "请将 .claude/skills/dev-flow/state/learnings.md 增量合并到 .dev-flow/learnings.md，
#  要求去重。合并完成后显示新增/跳过数量。"

# === 检查 flow-state 未提取经验 ===
grep -rl "Learnings" PLAN/ --include="*-flow-state.md" 2>/dev/null

# === 验证 ===
# /dev-flow   ← 应显示 quick/standard/full 三档预设

# === 清理（仅限 plugin 安装，确认 v2.0 正常后） ===
rm -rf .claude/skills/dev-flow/
```
