---
name: dev-flow:deploy
description: "Use when the user asks to deploy, publish, release, roll out, or verify a deployment for a project with config.deploy.enabled=true. Orchestrates precheck -> push gate -> rollback declaration -> deploy -> health check with evidence. Triggers: '部署', '发布', '上线', '发版', 'deploy', 'release', 'rollout'. Skip for: projects without deploy config, or CI/CD fully owned by external pipelines (only reference this skill)."
version: "3.1.0"
phase_index_ref: "phases/_index.yaml#14"
---

# dev-flow:deploy — 部署发布编排（独立命令）

> 定位：把发布从「聊天里敲一条命令」变成「预检→门禁→回滚声明→部署→健康检查」五步编排，
> 每步有证据。详细步骤见 `phases/14-deploy.md`（本 skill 的执行正文）。

## 何时用

- 项目 `config.deploy.enabled: true`，用户要求部署/发布/上线
- 部署后健康检查失败需要决策（回滚或人工介入）
- 需要查询/补齐最近一次部署的证据

## 快速流程

1. Read `phases/14-deploy.md` 按步骤执行（precheck → push 门禁 → 回滚声明 → run → health_check）
2. 每步命令取自 `{{config.deploy.*}}`，不在本 skill 里硬编码项目命令
3. 报告落 `.reports/deploy/`，关键结论回写 flow-state（活跃 flow 存在时）

## 硬性边界

1. **不可手写绕过**：部署命令只经本编排执行；跳步/拆步手动执行 = 违反发布纪律
2. **回滚先于部署**：未声明回滚路径（触发条件/命令/数据影响）不得执行部署
3. **门禁不可静默跳过**：跳过必须记录 Waiver（理由 + 批准人）
4. 生产写入属高风险动作：执行前需用户明确确认目标环境
5. 本 skill 不替代专项发布系统（K8s GitOps 等）；项目有专职发布流水线时，本 skill 只做编排入口与证据归集

## 相关

- 完整步骤：`phases/14-deploy.md`
- 配置：`.dev-flow.config.example.md` deploy 段
- 文档：`references/deploy.md`
