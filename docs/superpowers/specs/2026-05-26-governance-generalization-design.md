# 治理规则泛化设计 — MES 经验 → dev-flow 通用插件

**Status**: `REVIEW`
**Date**: 2026-05-26
**Source**: MES 项目 (yxkj-js-cim01) 30+ 天实战治理体系
**Scope**: 将 MES 项目中验证有效的治理机制泛化为通用规则，集成到 dev-flow 插件
**Version**: v2.0.2 → v2.1.0

## 1. 目标

从 MES 项目的 `.claude/rules/governance/` + `.claude/rules/chain/` + memory 中提取 7 类治理经验，泛化后集成到 dev-flow 插件，让所有使用 dev-flow 的项目都能受益。

**泛化原则**：每条规则必须不含任何项目特定内容（不提 Java/Vue/DB/JAR/MES），全部用通用表述 + `{{config.*}}` 占位符。

## 2. 集成架构

### 2.1 加载优先级

dev-flow 已有 config 机制：`{{config.project_rules.*}}` 字段指向项目级规则文件。

**优先级**：项目级 `.claude/rules/*.md` > dev-flow 内置 `references/governance/*.md`

每个 phase 的 Required Reading 段引用方式：

```
{{config.project_rules.<rule_name>}} — {说明}  # 项目级（优先）
references/governance/<rule_name>.md — {说明}  # dev-flow 内置（兜底）
```

如果 `config.project_rules.<rule_name>` 已配置且有值 → 只读项目级，跳过 dev-flow 内置。
如果未配置或不存在 → 读 dev-flow 内置版本。

### 2.2 config 字段新增

在 `.dev-flow.config.example.md` 的 `project_rules:` 段新增：

```yaml
project_rules:
  # ...现有字段...
  refactor_discipline: ".claude/rules/refactor-discipline.md"    # 新增
  feedback_lifecycle: ".claude/rules/feedback-lifecycle.md"      # 新增
  output_paths: ".claude/rules/output-paths.md"                  # 新增
```

注意 `doc_lifecycle` 已有（现有字段 `doc_lifecycle: ".claude/rules/design-doc-lifecycle.md"`），不需要新增。

## 3. 改动清单

### 3.1 嵌入 `phases/_common.md`（全局加载）

在 `§gate-verification` 段之后、`§required-reading-pattern` 段之前，新增两个段落。

#### §completion-evidence — 完成证据三列法

**来源**：MES `.claude/rules/governance/completion-evidence.md`
**插入位置**：`_common.md` 的 `§gate-verification` 和 `§required-reading-pattern` 之间

核心规则：宣告"完成/已修复/验证通过"前必须输出三列证据表（做了什么 / 怎么验的 / 证据位置）。

触发词：完成、已修复、验证通过、启动成功、审查通过、合并完成。

例外：纯文档变更、用户明确说"先做不要验证"、探索性问答、用户已在屏幕上看到结果。

反模式表：
- "已修复，请测试"没贴证据 → 必须给三列表格
- "编译通过"没贴日志路径 → 贴命令输出路径
- "测试跑过了"没贴报告路径 → 必须给报告/截图路径
- "所有都测了"没列清单 → 列出清单 + 每项结果

自检短语：写完结尾"完成"类话之前问自己——这三列里每一列我都能贴出来吗？证据位置真的存在吗？用户能不能根据证据位置自己复现？任一答 No → 不准说完成。

**泛化改造**：
- 删除 JAR 三件套、psql 查询模板等 MES 专有内容
- 验证命令使用 `{{config.build.*}}` 占位符（lint/test/build 命令）
- 产物路径引用 `§output-paths-reference`（见下方）
- 保留"三列证据表 + 反模式表 + 自检短语"结构

#### §clarification-threshold — 澄清阈值

**来源**：MES `.claude/rules/governance/clarification-threshold.md`
**插入位置**：`§completion-evidence` 之后、`§required-reading-pattern` 之前

5 种必问场景：
1. 需求含多义词（优化/导出/审批/通知/导入/搜索）+ 无范围说明 → 必问具体维度
2. 跨 ≥ 3 模块影响 → 必问是否分阶段
3. 业务规则解释（合规口径/审批层级/留档周期/状态机扩展）→ 必问
4. 用户原话 vs 项目惯例冲突 → 必问以哪个为准
5. 实施中发现改动范围超预期 3 倍 → 立即停止 + 必问

问法模板：X 有以下合理解读：A) 解读一（含场景+优缺点+工作量） B) 解读二 C) 其他。按当前理解会做 A，但 B 也合理。请确认。

约束：单任务内最多问 3 次；第 4 个问题自己整合决策事后汇报。禁止问的：命名/注释/缩进/lint 风格等微决策。

允许"不问"的场景：用户原话明确、引用已决策的文档、改 typo/lint 警告、用户明示"按你判断做"、本会话已问过。

反模式：默默选一种解读直接写代码、设计文档塞用户没要求的功能、假设用户已确认（实际没有）。

#### §output-paths-reference — 产物路径规范（轻量版）

**来源**：MES `.claude/rules/governance/output-paths.md`
**插入位置**：`§completion-evidence` 内部引用（证据位置必须指向正确目录）

不是独立段落，而是嵌入 `§completion-evidence` 中的路径参考表：

| 产物类型 | 输出路径 |
|---------|---------|
| E2E 截图 | `{{config.paths.screenshot_dir}}` |
| 审查报告 | `{{config.paths.reports_dir}}` |
| 设计文档 | `{{config.paths.plan_dir}}` |
| 临时文件 | `.tmp/`（已 gitignore） |
| 代码地图 | `{{config.paths.codemaps_dir}}` |

禁止：证据位置指向项目根目录。

### 3.2 新增 `references/governance/` （按需加载）

#### refactor-discipline.md — 重构纪律

**来源**：MES `.claude/rules/governance/refactor-discipline.md`
**被引用**：Phase 06 (implement) Required Reading 段
**config 字段**：`{{config.project_rules.refactor_discipline}}`（项目级优先）

核心规则："不留兜底是默认值。兜底是例外，必须明示理由。"

禁止的行为：新代码写完后保留旧实现"以防万一"、加 feature flag 无切换计划、注释掉旧代码、给旧函数加废弃标记但不清理调用方。

允许保留的白名单：生产数据迁移、跨 release 拆解、外部 API 契约、灰度发布回滚、用户明确要求。

三阶段检查：
- 设计阶段：PLAN 必须含"旧实现处置"小节（调用方列表 + 处置方式 + 保留理由）
- 实施阶段：新代码写完同 commit 删旧代码、旧测试改名/删除、搜索验证零残留
- 审查阶段：git diff 自查无并存、无 TODO、feature flag 有移除条件

反模式表：V2 函数并存、feature flag 无切换计划、旧测试被跳过、注释掉的旧代码块 + "备份用"。

**泛化改造**：删除 `grep *.java` 等语言特写，改为"搜索项目源码文件"。

#### feedback-lifecycle.md — Feedback → Rules 升级路径

**来源**：MES `.claude/rules/governance/feedback-memory-lifecycle.md`
**被引用**：Phase 12 (submit-learnings) Required Reading 段
**config 字段**：`{{config.project_rules.feedback_lifecycle}}`（项目级优先）

三级生命周期：
1. **反复犯** → 保留 + 加强（升级为 rules）
2. **已沉淀到项目规则** → 归档（移到 `.archived/YYYY-MM/`）
3. **不再适用** → 清理

升级路径：feedback 写入 memory → 同类错误第二次 → 创建 `.claude/rules/<name>.md`（含 paths frontmatter + 触发条件 + 强制流程 + 反模式）→ 原 feedback 加 `MIGRATED_TO:` 标记 → 移到归档目录 → MEMORY.md 移除索引。

反模式：feedback 全在 MEMORY.md 不清理、写完不升级、同一规则在 memory + rules 两处都有。

**泛化改造**：删除 MES 特定路径，保留"三问评估 + 三类处置 + 升级路径"流程。

#### output-paths.md — 产物路径规范（完整版）

**来源**：MES `.claude/rules/governance/output-paths.md`
**被引用**：`_common.md §output-paths-reference` 使用其精简版；完整版供项目按需加载
**config 字段**：`{{config.project_rules.output_paths}}`（项目级优先）

产物分流表：

| 产物类型 | 输出路径 |
|---------|---------|
| E2E 截图 | `{{config.paths.screenshot_dir}}` |
| 审查报告 | `{{config.paths.reports_dir}}` |
| 设计文档 | `{{config.paths.plan_dir}}` |
| 计划流程状态 | `{{config.paths.plan_dir}}`（与计划同目录） |
| 临时查询输出 | `{{config.paths.reports_dir}}` |
| 代码地图/统计 | `{{config.paths.codemaps_dir}}` |
| 临时文件 | `.tmp/`（已 gitignore） |

反模式：截图丢根目录、审查报告放计划目录、临时文件入库。

#### doc-lifecycle.md — 文档状态机与归档

**来源**：MES `.claude/rules/governance/design-doc-lifecycle.md`
**被引用**：Phase 01 (design) 和 Phase 04 (plan) Required Reading 段
**config 字段**：`{{config.project_rules.doc_lifecycle}}`（项目级优先）

注意：config example 中已有 `doc_lifecycle` 字段。dev-flow 内置版作为兜底——项目级不存在时使用。

命名规范：`YYYYMMDD_NN_kebab-case-description.md`

状态生命周期：`DRAFT → REVIEW → IMPLEMENTING → IMPLEMENTED → ARCHIVED`

目录结构：
```
{{config.paths.plan_dir}}/
├── YYYYMMDD_NN_*.md          # 活跃
├── Done/YYYY-QN/             # 已完成
├── Backlog/                  # 暂缓
└── .history/                 # 旧版备份
```

归档流程：改状态 → 移目录 → 备份旧版 → 清理引用。

### 3.3 新增 `hooks/pre-commit`

**来源**：MES `.githooks/pre-commit`（取通用部分）

三层检查：
1. **编码检查**（Python，跨平台）：BOM 标记 / CRLF 换行 / 非 UTF-8 拦截
2. **临时文件拦截**：`.tmp/`、`*.png`、`tmp-*` 等不该入库的文件
3. **Dev-flow 状态检查**：flow-state 存在未完成阶段时警告（不阻塞，仅提示）

**依赖**：Python 3+（编码检查脚本内嵌 Python）。doctor 脚本需追加 Python 检测。

不搬 MES 的：chain checkers、DDL 幂等检查、跨链节联动。

### 3.4 修改 Phase 文件（追加 Required Reading）

每个 phase 的 Required Reading 段追加规则时，遵循**项目级优先**模式：

**Phase 01 (design)** — 追加到 Required Reading：
```
{{config.project_rules.doc_lifecycle}} — 文档命名/状态/归档规范；如未配置则 Read references/governance/doc-lifecycle.md
```

**Phase 04 (plan)** — 追加到 Required Reading：
```
{{config.project_rules.doc_lifecycle}} — 同 Phase 01
```

**Phase 06 (implement)** — 追加到 Required Reading：
```
{{config.project_rules.refactor_discipline}} — 重构纪律（不留兜底默认值）；如未配置则 Read references/governance/refactor-discipline.md
```

**Phase 12 (submit-learnings)** — 追加到 Required Reading：
```
{{config.project_rules.feedback_lifecycle}} — Feedback → Rules 升级路径与归档流程；如未配置则 Read references/governance/feedback-lifecycle.md
```

### 3.5 修改安装脚本

#### install.sh 追加步骤

在 "Run doctor" 之前插入 "Deploy pre-commit hook" 步骤：

```bash
# 5. Deploy pre-commit hook
HOOK_TARGET=".githooks"
if [ ! -d "$HOOK_TARGET" ]; then
    mkdir -p "$HOOK_TARGET"
fi
if [ -f "$HOOK_TARGET/pre-commit" ]; then
    echo -e "${YELLOW}⚠️  $HOOK_TARGET/pre-commit already exists. Appending dev-flow checks.${NC}"
    # 追加 dev-flow 状态检查段（不覆盖已有内容）
    if ! grep -q "# dev-flow status check" "$HOOK_TARGET/pre-commit"; then
        cat "$TARGET/hooks/pre-commit.dev-flow-check" >> "$HOOK_TARGET/pre-commit"
    fi
else
    cp "$TARGET/hooks/pre-commit" "$HOOK_TARGET/pre-commit"
    chmod +x "$HOOK_TARGET/pre-commit"
fi
# 设置 hooksPath（仅在未配置时）
CURRENT_HOOKS=$(git config --get core.hooksPath 2>/dev/null || true)
if [ "$CURRENT_HOOKS" != "$HOOK_TARGET" ]; then
    git config core.hooksPath "$HOOK_TARGET"
    echo -e "${GREEN}✅ Set git core.hooksPath to $HOOK_TARGET${NC}"
fi
```

#### install.ps1 追加步骤

在 "Run doctor" 之前插入等效的 PowerShell 版本：

```powershell
# 5. Deploy pre-commit hook
$HOOK_TARGET = ".githooks"
if (-not (Test-Path $HOOK_TARGET)) {
    New-Item -ItemType Directory -Force -Path $HOOK_TARGET | Out-Null
}
if (Test-Path "$HOOK_TARGET/pre-commit") {
    Write-Host "⚠️  $HOOK_TARGET/pre-commit already exists. Appending dev-flow checks." -ForegroundColor Yellow
    $content = Get-Content "$HOOK_TARGET/pre-commit" -Raw
    if ($content -notmatch "# dev-flow status check") {
        Get-Content "$TARGET/hooks/pre-commit.dev-flow-check" | Add-Content "$HOOK_TARGET/pre-commit"
    }
} else {
    Copy-Item "$TARGET/hooks/pre-commit" "$HOOK_TARGET/pre-commit"
}
# 设置 hooksPath
$currentHooks = git config --get core.hooksPath 2>$null
if ($currentHooks -ne $HOOK_TARGET) {
    git config core.hooksPath $HOOK_TARGET
    Write-Host "✅ Set git core.hooksPath to $HOOK_TARGET" -ForegroundColor Green
}
```

### 3.6 修改 doctor 脚本

在 `doctor.sh` 和 `doctor.ps1` 的依赖检查段追加：

```bash
# Python check (required by pre-commit hook encoding checks)
command -v python3 >/dev/null 2>&1 || command -v python >/dev/null 2>&1 || {
    echo "WARN: python not found. Pre-commit hook encoding checks will be skipped."
}
```

```powershell
# Python check
if (-not (Get-Command python -ErrorAction SilentlyContinue) -and -not (Get-Command python3 -ErrorAction SilentlyContinue)) {
    Write-Host "WARN: python not found. Pre-commit hook encoding checks will be skipped." -ForegroundColor Yellow
}
```

### 3.7 版本升级

修改 `package.json` 中 `version` 字段：`2.0.2` → `2.1.0`

修改 `skills/dev-flow/SKILL.md` 中 `version` 字段：`2.0.2` → `2.1.0`

CHANGELOG.md 追加：

```markdown
## [2.1.0] - 2026-05-26

### Added
- 治理规则泛化（从 MES 项目提取）：
  - `phases/_common.md` 新增 §completion-evidence（完成证据三列法）
  - `phases/_common.md` 新增 §clarification-threshold（澄清阈值）
  - `references/governance/refactor-discipline.md`（重构纪律）
  - `references/governance/feedback-lifecycle.md`（Feedback → Rules 升级路径）
  - `references/governance/output-paths.md`（产物路径规范）
  - `references/governance/doc-lifecycle.md`（文档状态机与归档）
- `hooks/pre-commit`（编码/临时文件/dev-flow 状态检查）
- Phase 01/04/06/12 追加 governance Required Reading
- `.dev-flow.config.example.md` 新增 `refactor_discipline`/`feedback_lifecycle`/`output_paths` 配置字段
- doctor 脚本追加 Python 依赖检测
- install 脚本追加 pre-commit hook 部署步骤
```

## 4. 不改动的内容

- `skills/dev-flow/SKILL.md` 主路由逻辑不变（只改 version 字段）
- `skills/using-dev-flow/SKILL.md` 加载机制不变
- `prompts/` 目录（模板不动）
- `verifiers/` 目录（技术验证不动）
- `helpers/` 目录（工具函数不动）
- `patterns/` 目录（技术栈模式不动）

## 5. 完整文件改动表

| # | 文件 | 操作 | 改动内容 |
|---|------|------|---------|
| 1 | `phases/_common.md` | 修改 | 新增 §completion-evidence + §clarification-threshold + §output-paths-reference |
| 2 | `references/governance/refactor-discipline.md` | 新建 | 重构纪律通用规则 |
| 3 | `references/governance/feedback-lifecycle.md` | 新建 | Feedback 升级路径通用规则 |
| 4 | `references/governance/output-paths.md` | 新建 | 产物路径规范通用规则 |
| 5 | `references/governance/doc-lifecycle.md` | 新建 | 文档状态机通用规则 |
| 6 | `hooks/pre-commit` | 新建 | Pre-commit hook（编码+临时文件+状态检查） |
| 7 | `phases/01-design.md` | 修改 | Required Reading 追加 doc-lifecycle 引用 |
| 8 | `phases/04-plan.md` | 修改 | Required Reading 追加 doc-lifecycle 引用 |
| 9 | `phases/06-implement.md` | 修改 | Required Reading 追加 refactor-discipline 引用 |
| 10 | `phases/12-submit-learnings.md` | 修改 | Required Reading 追加 feedback-lifecycle 引用 |
| 11 | `scripts/install.sh` | 修改 | 追加 hook 部署步骤 |
| 12 | `scripts/install.ps1` | 修改 | 追加 hook 部署步骤 |
| 13 | `scripts/doctor.sh` | 修改 | 追加 Python 依赖检测 |
| 14 | `scripts/doctor.ps1` | 修改 | 追加 Python 依赖检测 |
| 15 | `.dev-flow.config.example.md` | 修改 | 新增 3 个 project_rules 字段 |
| 16 | `package.json` | 修改 | version 2.0.2 → 2.1.0 |
| 17 | `skills/dev-flow/SKILL.md` | 修改 | version 字段更新 |
| 18 | `CHANGELOG.md` | 修改 | 追加 v2.1.0 条目 |

## 6. 泛化质量标准

所有 governance 文件必须满足（实施时逐条检查）：
- [ ] 不含 `ktg-mes`、`osat-x`、`RuoYi`、`Element UI` 等项目专有名词
- [ ] 不含 `psql`、`mvn`、`vue-cli-service` 等工具专有命令（用 `{{config.build.*}}` 替代）
- [ ] 不含 `sys_menu`、`sys_role_menu` 等数据库表名
- [ ] 路径使用 `{{config.paths.*}}` 占位符
- [ ] 每条规则都有：触发条件 + 强制流程 + 反模式表 + 例外
- [ ] Phase 文件的引用遵循 `{{config.project_rules.*}}` 优先模式
- [ ] Pre-commit hook 的 Python 代码无语法错误（需实际测试）
- [ ] install 脚本的 bash/PowerShell 语法正确（需实际测试）

## 7. 测试计划

| 测试项 | 方法 | 通过标准 |
|--------|------|---------|
| `_common.md` 新段落被加载 | 在任意 dev-flow phase 执行时观察是否触发 §completion-evidence | 模型在声称"完成"前输出三列证据表 |
| Phase Required Reading 生效 | 触发 Phase 06 时观察是否加载 refactor-discipline | 模型在重构场景中不留兜底 |
| config 项目级优先 | 配置 `project_rules.refactor_discipline` 指向自定义文件 | 读取自定义文件而非内置版本 |
| config 未配置时兜底 | 不配置 `project_rules.refactor_discipline` | 自动读取 `references/governance/refactor-discipline.md` |
| pre-commit 编码检查 | 提交含 BOM 的文件 | 被 hook 拦截 |
| pre-commit 临时文件 | 提交 `.tmp/` 下的文件 | 被 hook 拦截 |
| install 脚本 hook 部署 | 执行 install.sh / install.ps1 | `.githooks/pre-commit` 存在且 `core.hooksPath` 已设置 |
| doctor Python 检测 | 无 Python 环境下运行 doctor | 输出 WARN 但不阻塞 |
