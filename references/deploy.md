# Deploy 部署发布面

> 来源：泛化自 OSAT-X 主仓发布编排理念（发布动作必须走编排脚本，不可手写绕过）。
> 定位：把「聊天里敲一条部署命令」变成「预检 → 门禁 → 回滚声明 → 部署 → 健康检查」五步编排，每步有证据。
> 可选模块：`config.deploy.enabled: true` 时启用，默认关闭零侵入。

## 为什么需要

- 部署是高风险外部写入：错环境、漏步骤、无回滚是三大事故源
- 手写部署命令 = 不可追溯：谁在什么版本上做了什么、检查了什么，全靠记忆
- 门禁与部署脱节：代码过了 push 门禁，但部署的内容可能是旧构建/未合入代码

## 五步编排（/dev-flow:deploy）

| 步 | 动作 | 命令来源 | 失败行为 |
|----|------|---------|---------|
| 1 预检 | 产物存在性/版本一致性/依赖可达 | `deploy.precheck` | 非零中止 |
| 2 门禁 | `verify-change --profile push` | gates 内核 | FAIL 中止（紧急回滚可 Waiver，须记录理由+批准人） |
| 3 回滚声明 | 触发条件/回滚命令/数据影响 | `deploy.rollback` | 未声明禁止部署 |
| 4 部署 | 执行发布 | `deploy.run` | 输出摘要进证据 |
| 5 健康检查 | 探活+关键路径冒烟 | `deploy.health_check` | 失败按回滚触发条件决策 |

报告落 `.reports/deploy/{YYYYMMDD-HHmm}-{env}.md`。

## 配置

```yaml
deploy:
  enabled: true
  env: staging
  precheck: "bash scripts/release-precheck.sh"
  run: "bash scripts/release-deploy.sh"
  health_check: "curl -sf http://localhost:8080/actuator/health"
  rollback: "bash scripts/release-rollback.sh"
```

doctor 检查：`precheck/run/health_check` 必填（FAIL）；`rollback` 未声明 WARN（但 phase 14 执行时是硬边界）；`env` 建议填写。

## 纪律边界

1. **不可手写绕过**：`deploy.run` 只经 `/dev-flow:deploy` 编排执行；项目成员不在聊天/脚本中手动拆步执行
2. **回滚先于部署**：Step 3 未完成禁止 Step 4
3. **门禁不可静默跳过**：跳过必须 Waiver（理由 + 批准人）进证据日志
4. **生产目标需显式确认**：执行前向用户确认 `deploy.env`
5. **不替代专职发布系统**：项目有 K8s GitOps/CI 流水线时，本模块只做编排入口与证据归集

## 与其他模块的关系

- gates push 门禁：Step 2 直接复用 `verify-change --profile push`
- requirements 池：部署报告可关联 REQ（STATUS 事件的 evidence_ref 指向报告）
- phase 08 merge-verify 的部署可达性轻核查是「合并前」视角；本模块是「发布时」视角

## 相关

- 执行正文：`phases/14-deploy.md`、`skills/dev-flow-deploy/SKILL.md`
- 门禁：`references/gates.md`
