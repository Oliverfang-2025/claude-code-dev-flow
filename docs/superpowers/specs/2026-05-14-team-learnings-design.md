# Team-Learnings 仓库架构设计

> 日期：2026-05-14
> 状态：方案设计完成，待讨论细节后实施
> 关联：基于 dev-flow v2.0 的跨项目经验共享需求

## 1. 目标

解决团队多人使用 dev-flow 时，经验沉淀分散在各项目本地的问题。通过独立 Git 仓库集中管理团队经验，实现：

- 跨项目经验复用（通用经验 + 技术栈经验）
- 多人协作贡献无冲突
- 与 dev-flow 无缝集成

## 2. 核心模型

### 双源加载

dev-flow 加载经验时遵循双源优先级：

1. **项目本地** `.dev-flow/learnings.md`（优先）— 项目特有的经验
2. **team-learnings 插件**（补充）— 团队共享的通用/技术栈/业务域经验

两源合并时，项目本地优先级更高；冲突不覆盖，以项目本地为准。

### Append-Only 协作

- 贡献者通过分支提 PR 追加新经验，不直接编辑已有条目
- CI 门控合并：语法校验 + 去重检测 + 敏感数据扫描
- 合并后由维护者整理归类

### 三级分类

基于对 MES 项目 83 条经验的统计分析：

| 分类 | 占比 | 内容 | 加载条件 |
|------|------|------|----------|
| **universal**（通用） | 36% | Git 技巧、调试模式、设计模式、命名规范 | 始终加载 |
| **stack**（技术栈） | 40% | Spring Boot、MyBatis、Vue2、PostgreSQL 等 | 匹配 `.dev-flow/config.md` 的 `stack.*` |
| **domain**（业务域） | 24% | MES 半导体、配方管理、CIM 流程等 | 匹配 `.dev-flow/config.md` 的 `project.domain`（新增字段） |

加载时仅读取匹配当前项目配置的文件，减少无关 token 消耗。实测估算：300-800 tokens/phase（全量约 4500 tokens）。

## 3. 仓库结构

```
claude-team-learnings/
├── .claude-plugin/
│   ├── marketplace.json              ← Claude Code 插件市场注册
│   └── plugin.json                   ← 插件元数据
├── skills/
│   └── using-team-learnings/
│       └── SKILL.md                  ← 入口 skill（平台检测 + 加载逻辑）
├── learnings/
│   ├── universal.md                  ← 通用经验
│   ├── stacks/
│   │   ├── spring-boot-mybatis.md    ← Spring Boot + MyBatis 栈
│   │   ├── express-prisma.md         ← Express + Prisma 栈
│   │   └── django-postgresql.md      ← Django + PostgreSQL 栈
│   └── domains/
│       ├── mes-semiconductor.md      ← MES 半导体制造
│       └── ecommerce.md              ← 电商业务
├── templates/
│   └── PR-template.md                ← 经验贡献 PR 模板
├── CLAUDE.md                         ← Claude Code 入口
├── GEMINI.md                         ← Gemini CLI 入口
├── AGENTS.md                         ← Codex 入口
└── .github/
    └── workflows/
        └── validate.yml              ← CI：语法校验 + 去重 + 敏感数据扫描
```

### marketplace.json 示例

```json
{
  "name": "team-learnings-marketplace",
  "description": "Team Learnings — 跨项目经验共享插件",
  "owner": {
    "name": "your-team",
    "url": "https://gitee.com/your-team"
  },
  "plugins": [
    {
      "name": "team-learnings",
      "description": "Cross-project experience sharing for dev-flow teams",
      "source": "./",
      "author": {
        "name": "your-team",
        "url": "https://gitee.com/your-team"
      }
    }
  ]
}
```

### learnings 文件格式

每条经验遵循统一格式：

```markdown
## LEARN-{YYYYMMDD}-{NNN}: {标题}

- **分类**: universal | stack:xxx | domain:xxx
- **来源项目**: {项目名}
- **触发场景**: {什么情况下适用}
- **经验内容**: {具体经验}
- **反模式**: {要避免的做法}（可选）

---
```

示例：

```markdown
## LEARN-20260508-001: MyBatis 动态 SQL 的 OGNL 空字符串陷阱

- **分类**: stack:spring-boot-mybatis
- **来源项目**: ktg-mes
- **触发场景**: MyBatis XML 中使用 `<if test="field != null">` 判断字符串字段
- **经验内容**: 当 `field = ""` 时，OGNL 表达式 `field != null` 为 true 但业务上可能需要视为空。推荐使用 `<if test="field != null and field != ''">` 双重判断
- **反模式**: 仅用 `field != null` 判断字符串，导致空字符串绕过条件分支

---
```

## 4. 去重策略

### 写入时去重（Phase 10 提取时）

1. 解析新经验的关键词集合
2. 与 team-learnings 仓库中同分类的已有条目计算 Jaccard 相似度
3. 相似度 ≥ 0.85 视为重复，跳过或合并

```
Jaccard(A, B) = |A ∩ B| / |A ∪ B|
阈值: 0.85（经验证在 MES 数据集上误判率 < 5%）
```

### CI 合并时去重

PR 提交后，CI 流水线自动：

1. 提取 PR 中新增条目的关键词
2. 与主分支已有条目比对
3. 相似度 ≥ 0.85 的条目标记为 `⚠️ potential-duplicate`
4. 维护者决定合并、去重或拒绝

## 5. 与 dev-flow 集成

### 5.1 双源 §load-learning

修改 `phases/_common.md` 的 `§load-learning` 为双源模式：

```markdown
§load-learning（双源模式）

1. 读取项目本地 `.dev-flow/learnings.md`（优先）
2. 检测 team-learnings 插件是否已安装（Skill "team-learnings" 可用）
3. 若已安装，加载匹配当前 stack/domain 的经验（补充，不覆盖本地）
4. 合并去重：本地已有则跳过插件中相同条目
```

### 5.2 新增子 skill：dev-flow:merge-learnings

```
/dev-flow:merge-learnings [mode]

mode:
  - interactive（默认）: 展示待合并经验，逐一确认
  - dry-run: 仅输出预览，不实际执行
  - ci: CI 环境使用，自动去重 + 提交
```

执行流程：

1. 读取项目本地 `.dev-flow/learnings.md` 中未同步的条目
2. 按 universal / stack / domain 分类
3. 与 team-learnings 仓库比对去重
4. 创建分支 `learning/{YYYYMMDD}-{author}-{flow-id}`
5. 追加到对应分类文件
6. 提交 PR

### 5.3 Phase 10 submit-learnings 增强

现有 Phase 10 的 submit-learnings 步骤增加一个选项：

```
提交经验到：
  [1] 项目本地 .dev-flow/learnings.md（默认，仅影响本项目）
  [2] team-learnings 仓库（跨项目共享，需 team-learnings 插件已安装）
  [3] 两者都提交
```

选择 2 或 3 时，自动执行 merge-learnings 逻辑。

## 6. 贡献路径

### 路径 1：自动提取（Phase 10）

通过 dev-flow 正常流程的 Phase 10 自动触发。开发者无需手动操作。

### 路径 2：半自动（/dev-flow:merge-learnings）

在任何时候手动触发，交互式选择要贡献的经验条目。

### 路径 3：手动 PR

直接编辑 team-learnings 仓库的 learnings 文件，提 PR。适合非 dev-flow 项目也贡献经验的场景。

## 7. CI 流水线

### validate.yml

```yaml
name: Validate Learnings
on:
  pull_request:
    paths:
      - 'learnings/**'

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Syntax Check
        run: |
          # 验证每条经验包含必需字段
          # 分类、来源项目、触发场景、经验内容

      - name: Dedup Check
        run: |
          # 提取 PR 新增条目关键词
          # 与主分支已有条目计算 Jaccard 相似度
          # 标记 ≥ 0.85 的条目

      - name: Sensitive Data Scan
        run: |
          # 检测 IP、密码、Token、内部 URL 等
          # 发现则阻止合并
```

## 8. 版本管理

- 日历版本号：`v{YYYY}.{MM}.{N}`（如 `v2026.05.1`）
- 每月由维护者汇总当月合并的经验，打版本标签
- 分支策略：`learning/{YYYYMMDD}-{author}-{flow-id}`

## 9. 安装使用

### 安装

```
# 在 Claude Code 中
/plugin add-marketplace git https://gitee.com/your-team/claude-team-learnings.git
/plugin install team-learnings@team-learnings-marketplace
```

### 使用

安装后自动生效。dev-flow 各 phase 的 `§load-learning` 会自动加载匹配的经验。

### 贡献

```
/dev-flow:merge-learnings           # 交互式贡献
/dev-flow:merge-learnings dry-run   # 预览模式
```

## 10. MES 项目经验迁移

将 MES 项目 `.dev-flow/learnings.md` 中的 83 条经验按三级分类迁移：

| 分类 | 条目数 | 目标文件 |
|------|--------|----------|
| universal | 30 | `learnings/universal.md` |
| stack: spring-boot-mybatis | 33 | `learnings/stacks/spring-boot-mybatis.md` |
| domain: mes-semiconductor | 20 | `learnings/domains/mes-semiconductor.md` |

迁移时保持原始 `LEARN-` ID 不变，追加来源项目标记。

## 11. 待讨论事项

- [ ] 仓库托管平台（Gitee / GitHub / 私有 GitLab）
- [ ] CI 流水线的敏感数据扫描规则细化
- [ ] Jaccard 相似度阈值是否需要按分类调优
- [ ] 维护者权限模型（谁负责合并 PR）
- [ ] `.dev-flow/config.md` 是否需要新增 `project.domain` 字段
- [ ] 是否需要 team-learnings 的 Web 界面或搜索功能
- [ ] 经验条目的生命周期管理（过时经验的归档/删除机制）

## 12. 实施路线图（草案）

### 阶段 1：仓库搭建

- 创建 `claude-team-learnings` 仓库
- 编写 marketplace.json / plugin.json / CLAUDE.md
- 迁移 MES 项目 83 条经验到三级分类

### 阶段 2：dev-flow 集成

- 修改 `phases/_common.md` 的 `§load-learning` 为双源模式
- 新增 `skills/dev-flow:merge-learnings/SKILL.md`
- 增强 Phase 10 submit-learnings 选项

### 阶段 3：CI 自动化

- 编写 `.github/workflows/validate.yml`
- 实现语法校验 + 去重检测 + 敏感数据扫描
- 测试端到端贡献流程

### 阶段 4：优化

- Token 消耗监控和优化
- 经验条目质量评分
- 过时经验归档机制
