---
name: dev-flow:commit
description: "原子提交拆分（不自动push）。Triggers: '/dev-flow:commit', '提交', 'commit'. Merge: dev-flow phase 10 + atomic commit strategy."
version: "2.2.1"
phase_index_ref: "phases/_index.yaml#10"
---

# Commit: 原子提交

> 合并自 dev-flow phase 10 + 原子提交分组策略

## 前置检查

- 读取 flow-state 中 `preset` 字段：
  - **preset=quick**：跳过 Phase 08/09 前置检查，直接进入 commit
  - **preset=standard/full**：要求 Phase 09 (merge-verify) = completed
  - **无 preset**（单阶段调用）：要求 Phase 09 = completed，用户确认可跳过
- 前置不满足 → 按 preset 规则处理（quick 自动跳过，其他提示先做缺失阶段）

## 项目配置

Read `.dev-flow/config.md`，缓存 config。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

## Part I: 原子提交原则

### 分组策略（按依赖顺序）

提交必须按以下依赖顺序拆分：

1. **.gitignore** — 忽略规则变更（先于所有代码）
2. **DDL** — 数据库 schema 变更（先于后端，后端依赖表结构）
3. **后端核心** — 按 `{{config.stack.layer_order}}` 定义的层次顺序执行（默认由内向外）。以下为 Java/MyBatis 常见顺序作为参考：Domain → Mapper → Service → Controller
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

## Part I-B: Checkpoint Tag 管理

> e2e 等高风险操作前创建的 Git tag，由 commit 阶段统一管理生命周期。

### Tag 生命周期

| 事件 | Tag 操作 | 说明 |
|------|---------|------|
| e2e 执行前 | 自动创建 `dev-flow-checkpoint-{session_id}` | 由 e2e Phase 0 发起，commit 阶段负责最终清理 |
| commit 成功 | 删除对应 checkpoint tag | 全部原子提交完成后清理 |
| commit 失败/中断 | 保留 checkpoint tag | 提示用户可回滚 `git reset --hard ${tag}` |

### 清理规则

1. 执行 `git tag -l 'dev-flow-checkpoint-*'` 列出所有 checkpoint tag
2. 对每个 tag：检查对应 flow-state 是否 completed → 已完成则删除 tag
3. 未完成的 tag 保留并输出警告
4. 最终确认无孤立 checkpoint tag

## Part II: Dev-Flow 提交执行

### 执行步骤

Read `{skill_base}/phases/10-commit.md`，按指令执行：

1. **Review All Changes** — `git diff` 审查所有变更
2. **Categorize Changes** — 按 Part I 的分组策略分类
3. **Split Commits** — 按依赖顺序逐组提交
4. **Verify Each Commit** — 每次提交后确认
5. **Update Flow State** — Phase 10 → completed
6. **Capture Learning** — 记录提交经验

### 完成动作

Read `{skill_base}/phases/_common.md §update-flow-state`
Read `{skill_base}/phases/_common.md §capture-learning`

输出完成信息 + 下一步建议：
- `/dev-flow:submit-learnings`（可选）
- 或提示 `/dev-flow:update` 检查上游更新
