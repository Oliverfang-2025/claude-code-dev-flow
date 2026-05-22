# Learning Pipeline（学习数据沉淀 + 变更管理）

> 版本历史：v1.0 → v1.1（去除自修改风险）→ v1.2（通用插件化）→ v2.0（多平台 + superpowers 内嵌）。下文中 v1.1/v1.2 标记指历史变更点。

> 从 SKILL.md 抽离的学习机制详细规则。
> dev-flow v1.2 起去除"自修改 skill 文件"风险，改为只追加 learnings.md + 提示用户提 PR。

## 学习维度

| 维度 | 存储 | 作用 |
|------|------|------|
| Phase 执行经验 | `.dev-flow/learnings.md` | 唯一沉淀点；每个 Phase 启动时按 phase 标签加载 |
| 流程度量 | `.dev-flow/metrics.md` | 阶段耗时、失败率、迭代次数 |

> **单点沉淀原则**：所有学习数据**只**写入 `.dev-flow/learnings.md`，不向其他位置（如 `.project-knowledge/`）同步。
> **去除自修改风险**：不再自动修改 prompts/* 模板（v1.1 旧行为已删除）。模板优化建议输出文本提示，由用户决定是否提 PR。

## 学习触发点

```
每个 Phase 完成时 → 仅在符合 capture-learning 触发条件时记录到 flow-state（见 phases/_common.md §capture-learning）
Phase 10/11/12 完成时 → 执行学习汇总:
  1. 合并去重 → .dev-flow/learnings.md（按 phase 标签分区）
  2. 模板优化建议（输出提示文本，不修改文件）
  3. 度量数据 → .dev-flow/metrics.md
```

## 学习应用方式

- **Phase 启动时**：Grep `.dev-flow/learnings.md` 中 `[phase:NN]` 标签，仅加载相关条目
- **Review 时**：加载历史常见问题模式，纳入 review checklist
- **E2E 时**：加载历史常见失败模式，作为必测项

## 增量去重规则

写入 learnings.md 前必须执行语义比对：
1. 相同语义 → 跳过
2. 部分重叠 → 合并（保留新条目的额外细节）
3. 全新内容 → 追加
4. 冲突内容 → 以新替旧（保留旧条目摘要在历史区）

## learnings.md 结构

```markdown
# dev-flow Learnings

## [phase:01] Design 阶段经验
| 日期 | 经验 | 触发 | 预防 |
| 2026-XX-XX | ... | ... | ... |

## [phase:04] Plan 阶段经验
...

## [phase:06] Implement 阶段经验
...

## 常见问题模式（≥3 次）
| 类别 | 典型问题 | 累计次数 | 预防方式 |
| 编译失败 | 缺 import | 12 | 用 verifiers/build.md Step 2 预扫描 |

## 模板优化建议（待用户提 PR）
| 日期 | 建议项 | 触发原因 | 影响范围 |
| 2026-XX-XX | design-template §11a 加状态色检查 | 累计 4 次审查发现 | prompts/design-template.md |
```

## 变更管理流程

所有学习数据 / 模板变更通过 PR 提交（不再自动修改文件）。

### 用户主动提 PR

```
Phase 10 commit 完成后:
  → 自动提示: "本次积累 N 条新经验，是否提交到仓库？"
  → 用户确认 → 执行 /dev-flow:submit-learnings:
      1. 检测变更文件（learnings / metrics）
      2. 创建分支: learning/{YYYYMMDD}-{flow-id}
      3. 复制变更 + commit + push
      4. 创建 PR 到 main（手动到 gitee 创建，本地输出 PR 命令）
  → 团队 review → merge

团队成员获取更新:
  → /dev-flow:update
      1. 检查远程版本 vs 本地版本
      2. 显示 CHANGELOG
      3. 用户确认 → git pull + 保留本地学习数据
```

### 变更类型分类

| 变更类型 | 管理方式 | 审批人 |
|---------|---------|--------|
| 学习数据（learnings/metrics） | PR: `learning/` 分支 | 团队 lead |
| 模板优化（prompts/） | PR: `learning/` 分支（同上）| 团队 lead |
| Phase / SKILL 代码 | PR: `feature/` 分支 | 团队 lead |
| 紧急修复 | 直接 push main（仅限授权人）| 授权人 |

## 反模式（v1.2 起禁止）

| ❌ 已废弃（v1.1 旧行为） | ✅ 新行为 |
|--------------------|---------|
| 检测到问题 ≥3 次 → 自动修改 prompts/* 文件 | 输出提示文本到 learnings.md "模板优化建议"区，等用户提 PR |
| 全量读 learnings.md（每个 phase）| Grep 仅匹配 `[phase:NN]` 标签的条目 |
| 学习数据多源同步（learnings.md + .project-knowledge/） | 仅 learnings.md 单源 |

