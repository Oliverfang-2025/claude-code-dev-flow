# Phase 12 — Update（检查并安装更新）

> Trigger: `/dev-flow:update`
> 这是一个独立命令，不在 11 步主流程中。

## Objective

检查 Gitee 远程仓库是否有新版本，如有则拉取更新。更新只作用于 dev-flow 安装目录，不覆盖业务项目根目录的 `.dev-flow/config.md`。

## Step-by-Step Instructions

### Step 1: Read Current Version

Read `package.json` from the dev-flow installation directory:
```
{dev-flow-repo-path}/package.json → {"version": "x.y.z"}
```

### Step 2: Check Remote Version

查询远程仓库最新版本：

```bash
# 进入 dev-flow 本地仓库
cd {dev-flow-repo-path}

# 拉取最新
git fetch origin main

# 读取远程最新版本
git show origin/main:package.json | grep '"version"' | head -1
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
cd {dev-flow-repo-path}
git status --short
git rev-parse HEAD   # 记录回滚 SHA
git pull origin main
```

安装方式：`git pull` 拉取后 dev-flow 文件自动更新，无需额外安装脚本。

**保留本地数据**：业务项目根目录的 `.dev-flow/config.md`、`.dev-flow/learnings.md`、`.dev-flow/flow-state/` 不在 dev-flow 安装目录内，更新不会覆盖。

### Step 7: Verify Update

```bash
# 验证版本
grep '"version"' package.json

# 重新体检业务项目配置（从业务项目根目录执行）
bash {skill_base}/scripts/doctor.sh  # Windows 用 powershell -File {skill_base}/scripts/doctor.ps1
```

### Step 8: Output Result

```
✓ 已更新到 v{new_version}
  新增: {summary}
  更新文件: {N} 个

  保留项目配置: .dev-flow/config.md
  回滚命令: cd {dev-flow-repo-path} && git checkout {previous_sha}
```

## Error Handling

| Condition | Action |
|-----------|--------|
| 远程仓库未配置 | 提示用户配置: `cd {repo} && git remote add origin {url}` |
| 网络不可达 | 提示检查网络，稍后重试 |
| 合并冲突 | 提示用户手动解决: `cd {repo} && git pull` |
| 更新后异常 | 使用更新前记录的 SHA 回滚: `git checkout {previous_sha}` |
| stale `in_progress` | 生成 `RESUME.md`，重新核对版本/远程/回滚 SHA 后继续 |
