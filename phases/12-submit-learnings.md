# Phase 12 — Submit Learnings（提交学习数据到仓库）

> Trigger: Phase 10 完成后自动提示，或手动执行 `/dev-flow:submit-learnings`
> 这是一个独立命令，不在 10 步主流程中。

## Objective

将本次 dev-flow 积累的学习数据、度量数据、模板优化提交到 dev-flow Gitee 仓库，通过 PR 合入 main 分支，供团队共享。

## Pre-conditions

- Phase 10 (commit) completed
- dev-flow 本地仓库存在且配置了 remote

## Step-by-Step Instructions

### Step 1: Detect Changes

比较当前安装目录和 dev-flow 仓库中的文件，检测哪些文件有变更：

```bash
DIFF_FILES=""

# 检查 learnings.md
diff {skill-dir}/state/learnings.md {repo-dir}/state/learnings.md && \
  DIFF_FILES="$DIFF_FILES state/learnings.md"

# 检查 metrics.md
diff {skill-dir}/state/metrics.md {repo-dir}/state/metrics.md && \
  DIFF_FILES="$DIFF_FILES state/metrics.md"

# 检查 prompts/ 模板是否被自优化修改
for f in {skill-dir}/prompts/*.md; do
  basename=$(basename $f)
  diff "$f" "{repo-dir}/prompts/$basename" && \
    DIFF_FILES="$DIFF_FILES prompts/$basename"
done
```

### Step 2: Prompt User

如果检测到变更：

```
本次 Dev-Flow 积累了以下变更:
- state/learnings.md: +{N} 条新经验
- state/metrics.md: +1 次执行记录
- prompts/{file}: 模板已优化

是否提交到 dev-flow 仓库? (Y/n)
```

如果没有变更：
```
本次无新增学习数据需要提交。
```
→ 结束

### Step 3: Create Learning Branch

```bash
cd {dev-flow-repo-path}
git checkout main
git pull origin main
git checkout -b learning/{YYYYMMDD}-{flow-id}
```

### Step 4: Copy Changed Files

```bash
# 复制变更文件到仓库
cp {skill-dir}/state/learnings.md {repo-dir}/state/learnings.md
cp {skill-dir}/state/metrics.md {repo-dir}/state/metrics.md

# 如果模板被优化
cp {skill-dir}/prompts/*.md {repo-dir}/prompts/

# 如果 phase 文件被修改
cp {skill-dir}/phases/*.md {repo-dir}/phases/
```

### Step 5: Commit Changes

```bash
cd {dev-flow-repo-path}
git add state/learnings.md state/metrics.md
# 如果有模板或 phase 变更:
git add prompts/ phases/

git commit -m "$(cat <<'EOF'
learning: {flow-id} — {N} 条新经验 + {N} 次度量记录

新增 Phase 执行经验:
- {summary of key learnings}

Review 问题模式更新:
- {summary if any}

E2E 失败模式更新:
- {summary if any}

模板优化: {yes/no, list if yes}
知识同步: {N} 条

Flow-ID: {flow-id}
Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

### Step 6: Push and Create PR

```bash
cd {dev-flow-repo-path}
git push -u origin learning/{YYYYMMDD}-{flow-id}

# 创建 PR
# 使用 Gitee API 或提示用户手动创建
echo "请在 Gitee 上创建 PR:"
echo "  分支: learning/{YYYYMMDD}-{flow-id} → main"
echo "  标题: learning: {flow-id} — {N} 条新经验"
```

如果有 `gh` 或 `gitee` CLI：

```bash
# 如果是 GitHub（使用 gh）
gh pr create --title "learning: {flow-id}" --body "..."

# 如果是 Gitee（暂无官方 CLI，提示用户手动创建）
```

### Step 7: Output Summary

```
学习数据已提交:
  分支: learning/{YYYYMMDD}-{flow-id}
  文件: state/learnings.md, state/metrics.md {, prompts/xxx}
  
  请在 Gitee 上创建 PR:
  {gitee-repo-url}/pulls/new?source=learning/{branch}

  团队成员更新:
  /dev-flow:update
```

### Step 8: Switch Back

```bash
cd {dev-flow-repo-path}
git checkout main
```

## Error Handling

| Condition | Action |
|-----------|--------|
| dev-flow 仓库路径未找到 | 提示用户配置: 在 flow-state 中记录仓库路径 |
| remote 未配置 | 提示: `git remote add origin {gitee-url}` |
| Push 失败（权限） | 提示用户检查 Gitee SSH key / access token |
| 分支已存在 | 追加 `-v2`, `-v3` 后缀 |
| 无 CLI 工具创建 PR | 输出 PR 创建 URL，用户手动操作 |

## PR Review 建议

给 review 者（通常是团队 lead）的 checklist：
- [ ] 学习经验是否有价值（非显而易见的发现）
- [ ] 模板优化是否合理（不影响已有结构）
- [ ] 无敏感信息泄露（不包含具体业务数据）
- [ ] 增量去重正确（无重复条目）
