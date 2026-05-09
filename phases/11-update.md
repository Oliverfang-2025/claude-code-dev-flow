# Phase 11 — Update（检查并安装更新）

> Trigger: `/dev-flow:update`
> 这是一个独立命令，不在 10 步主流程中。

## Objective

检查 Gitee 远程仓库是否有新版本，如有则拉取更新并重新安装。

## Step-by-Step Instructions

### Step 1: Read Current Version

Read `.version` file from the skill installation directory:
```
{skill-dir}/.version → {"installedVersion": "x.y.z", "installedAt": "..."}
```

### Step 2: Check Remote Version

查询远程仓库最新版本：

```bash
# 进入 dev-flow 本地仓库
cd {dev-flow-repo-path}

# 拉取最新
git fetch origin main

# 读取远程最新版本
git show origin/main:SKILL.md | grep 'version:' | head -1
```

### Step 3: Compare Versions

```
如果远程版本 > 本地版本:
  → 提示用户有更新可用
  → 显示 CHANGELOG 摘要

如果远程版本 = 本地版本:
  → 提示"已是最新版本"
  → 结束

如果无法连接远程:
  → 提示"无法连接远程仓库，请检查网络"
  → 结束
```

### Step 4: Display Changelog

如果有更新，显示变更摘要：

```bash
git log {local_version}..origin/main --oneline
```

### Step 5: Ask User to Update

```
发现新版本: v{old} → v{new}

变更内容:
- {commit1}: {message}
- {commit2}: {message}
- ...

是否更新? (Y/n)
```

### Step 6: Apply Update

用户确认后：

```bash
# 拉取最新代码
cd {dev-flow-repo-path}
git pull origin main
```

安装方式：`git pull` 拉取后 dev-flow 文件自动更新，无需额外安装脚本。
Phase 文件、prompts 模板、state 数据在 skill 目录内直接生效。

**保留本地数据**：install 脚本不覆盖 `state/learnings.md` 和 `state/metrics.md`。

### Step 7: Verify Update

```bash
# 验证版本
cat {skill-dir}/.version
```

### Step 8: Output Result

```
✓ 已更新到 v{new_version}
  新增: {summary}
  更新文件: {N} 个

  保留本地学习数据: learnings.md ({entries} 条经验), metrics.md ({sessions} 次记录)
```

## Error Handling

| Condition | Action |
|-----------|--------|
| 远程仓库未配置 | 提示用户配置: `cd {repo} && git remote add origin {url}` |
| 网络不可达 | 提示检查网络，稍后重试 |
| 合并冲突 | 提示用户手动解决: `cd {repo} && git pull` |
| install 失败 | 提示手动执行安装脚本 |
