# Phase 14 — Deploy（部署与发布验证，可选）

> Trigger: `/dev-flow:deploy`
> 这是一个独立命令，不在 11 步主流程中；仅当项目 `config.deploy.enabled: true` 时可用。
> 理念来源：OSAT-X 主仓发布编排（发布动作必须走编排脚本，不可手写绕过）。

## Objective

把「预检 → 门禁 → 部署 → 健康检查 → 回滚声明」串成一次可追溯的发布：每步有命令、有输出、有证据；回滚路径先于部署声明。

## 前置条件（doctor 检查）

- `config.deploy.enabled: true`
- `deploy.precheck` / `deploy.run` / `deploy.health_check` 已配置（`deploy.rollback` 可声明式填写）
- 变更已按流程合入目标分支（push 门禁绿），或用户显式确认部署未合入分支的风险

## Step-by-Step Instructions

### Step 1: 预检（precheck）

执行 `{{config.deploy.precheck}}`（典型：构建产物存在性、版本号一致性、依赖服务可达）。

- 非零退出 → **中止**，输出预检失败项；不进入部署。

### Step 2: 推送门禁确认

```bash
node {skill_base}/scripts/gates/verify-change.cjs --profile push
```

- FAIL → **中止**（部署的内容必须先过与推送相同的门禁）。
- 用户明确要求跳过（紧急回滚场景）→ 记录 Waiver 进 flow-state 证据日志，注明理由与批准人。

### Step 3: 回滚路径声明（先于部署）

在部署 evidence 中写明：

```markdown
## Rollback Plan
- 触发条件: {健康检查连续失败 N 次 / 关键路径不可用 / 用户指令}
- 回滚命令: {config.deploy.rollback 或人工步骤}
- 数据影响: {是否需要数据回滚 / 是否前向兼容}
```

未写回滚路径 → **禁止执行 Step 4**。

### Step 4: 执行部署（run）

执行 `{{config.deploy.run}}`。要求：

- 只能经本 phase 编排执行，不在聊天/脚本中手动拆步执行
- 输出（stdout/stderr 摘要）保存进 evidence

### Step 5: 健康检查（health_check）

执行 `{{config.deploy.health_check}}`（典型：HTTP 探活 + 关键接口冒烟）。

- 通过 → 记录 PASS 与响应摘要
- 失败 → 按回滚触发条件判断：立即执行回滚或人工决策（不静默继续）

### Step 6: 输出部署报告

写入 `.reports/deploy/{YYYYMMDD-HHmm}-{env}.md`：

| 项 | 值 |
|---|---|
| 环境/目标 | {config.deploy.env} |
| 版本/commit | {git rev-parse HEAD} |
| 预检/门禁/部署/健康检查 | PASS/FAIL + 证据路径 |
| 回滚路径 | 已声明（触发条件/命令/数据影响） |

## Gate

- 本 phase 完成 = 预检 PASS + 门禁 PASS（或带 Waiver）+ 回滚已声明 + 部署执行 + 健康检查有结论
- 任一环缺失 → 不得声称「已部署」
