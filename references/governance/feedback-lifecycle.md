# Feedback Memory 生命周期管理

> 通用规则 — 适用于所有使用 dev-flow 的项目。
> 已稳定遵守的 feedback 应升级为项目规则；反复违反的应加强；不再适用的应归档。

## 评估流程（定期或 retro 时附带）

### Step 1：列出所有 feedback

检查项目记忆目录中的所有 feedback 文件。

### Step 2：逐条评估（三问）

每条 feedback 回答：

1. **过去 30 天内是否反复发生同类错误？**
   - 是 → 加强（升级为项目规则）
   - 否 → 进入第 2 问

2. **用户是否在 30 天内主动提及过同类问题？**
   - 是 → 保持活跃
   - 否 → 进入第 3 问

3. **是否已经沉淀到项目规则文件中（如 `.claude/rules/*.md`）？**
   - 是 → 归档（移到 `.archived/`）
   - 否 → 升级 + 归档

### Step 3：三类处置

| 状态 | 处置 | 动作 |
|------|------|------|
| 仍反复犯 | 保留索引 + 加强 | 升级为 `.claude/rules/<name>.md` 项目规则 |
| 稳定遵守 | 升级后归档 | 创建规则文件 → 原 feedback 移到归档目录 |
| 已升级为规则 | 归档 | 移到 `memory/.archived/YYYY-MM/` + 从索引移除 |

### Step 4：归档目录

```
memory/
├── feedback_*.md           # 活跃（反复犯 / 用户最近提及）
├── .archived/              # 已升级 / 已稳定
│   ├── YYYY-MM/
│   │   ├── feedback_xxx.md
│   │   └── MIGRATION-NOTES.md  # 归档原因 + 对应规则文件
│   └── ...
└── MEMORY.md               # 只索引活跃的
```

## 升级路径（feedback → rules）

升级时必做：

1. 在 `.claude/rules/<name>.md` 创建规则文件
2. 加 frontmatter `paths:` 指定加载范围
3. 内容包含：触发条件 + 强制流程 + 反模式表 + 例外
4. 在原 feedback 文件头部加：`MIGRATED_TO: .claude/rules/<name>.md`
5. 把 feedback 移到 `.archived/YYYY-MM/`
6. 从 MEMORY.md 移除索引行

## 反模式

| 反模式 | 替代 |
|--------|------|
| feedback 全部一直在 MEMORY.md 不清理 | 定期归档已稳定遵守的 |
| feedback 写完不升级规则，反复加新 feedback | 第二次同类错误就升级为规则 |
| 同一规则在 memory + rules 两处都有 | 升级后 feedback 归档，单一真源 |
| 归档后 MEMORY.md 索引没清 | Step 4 必清索引 |

## 与 dev-flow 的集成

- **Phase 12 (submit-learnings)**：学习数据提交时，按本规则评估是否需要升级
- **定期回顾**：配合项目 retro 流程，检查 feedback 生命周期
- **归档路径**：产物归档遵循 `references/governance/output-paths.md` 路径规范
