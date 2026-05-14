---
name: dev-flow:commit
description: "原子提交拆分（不自动push）。Triggers: '/dev-flow:commit', '提交', 'commit'. Merge: dev-flow phase 10 + atomic commit strategy."
version: "2.0.0"
---

# Commit: 原子提交

> 合并自 dev-flow phase 10 + 原子提交分组策略

## 前置检查

- 验证 flow-state 中 Phase 09 (merge-verify) = completed
- quick 通道允许跳过 Phase 08 (e2e) 和 Phase 09 (merge-verify)
- 前置不满足 → 提示先做缺失阶段 / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。

## Part I: 原子提交原则

### 分组策略（按依赖顺序）

提交必须按以下依赖顺序拆分：

1. **.gitignore** — 忽略规则变更（先于所有代码）
2. **DDL** — 数据库 schema 变更（先于后端，后端依赖表结构）
3. **后端核心** — Domain → Mapper → Service → Controller（由内向外）
4. **前端** — API 调用 → 组件 → 路由（由底层到 UI）
5. **集成** — 配置文件、环境变量、权限 SQL
6. **E2E 测试** — 测试代码（最后，依赖所有功能就位）

### 提交信息规范

格式：`{type}({scope}): {description}`

| 字段 | 说明 | 示例 |
|------|------|------|
| type | feat / fix / refactor / test / docs / chore | feat |
| scope | 模块名（从 design-doc 提取） | md-material |
| description | 简洁描述这组变更 | add material zone CRUD |

### 每次提交前的检查

- [ ] `git diff --cached` 审查暂存内容（确认包含预期变更）
- [ ] 无敏感数据（密码、token、内部 IP、密钥）
- [ ] 无多余文件（临时文件、IDE 配置、编译产物）
- [ ] 编译通过（仅提交可编译的代码）

### 不自动 push

commit 后提示用户确认是否 push。不自动执行。

## Part II: Dev-Flow 提交执行

### 执行步骤

Read `phases/10-commit.md`，按指令执行：

1. **Review All Changes** — `git diff` 审查所有变更
2. **Categorize Changes** — 按 Part I 的分组策略分类
3. **Split Commits** — 按依赖顺序逐组提交
4. **Verify Each Commit** — 每次提交后确认
5. **Update Flow State** — Phase 10 → completed
6. **Capture Learning** — 记录提交经验

### 完成动作

Read `phases/_common.md §update-flow-state`
Read `phases/_common.md §capture-learning`

输出完成信息 + 下一步建议：
- `/dev-flow:submit-learnings`（可选）
- 或提示 `/dev-flow:update` 检查上游更新
