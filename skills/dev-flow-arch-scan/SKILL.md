---
name: dev-flow:arch-scan
description: "Use when the user asks for a codebase architecture review, tech debt scan, refactoring candidates, or wants to improve code structure without a specific feature request. Read-only scan producing a prioritized improvement report; user picks candidates, rejected ones get ADRs. Triggers: '架构体检', '架构扫描', '技术债', '重构候选', '代码结构改进', 'arch scan', 'tech debt', 'refactor survey'. Skip for: feature requests (use main flow), single-file refactors (use /dev-flow:quick)."
version: "3.2.0"
phase_index_ref: "phases/_index.yaml#15"
---

# dev-flow:arch-scan — 架构体检与重构立项（独立命令）

> 定位：需求池的对偶——to-spec 进需求，arch-scan 清债务。**只读体检**：热点定位 → 五类摩擦 → 删除测试过滤 → 报告 → 用户选 → 立项或 ADR。
> 详细步骤见 `phases/15-arch-scan.md`（本 skill 的执行正文）。

## 何时用

- 用户感觉"这块越改越难改"但没有具体需求
- 版本间隙想做技术债清理，要一份有优先级的候选清单
- 大重构前先摸底

## 快速流程

1. Read `phases/15-arch-scan.md` 按步骤执行
2. 只读：不因扫描顺手改任何代码
3. 报告落 `.reports/arch-scan/`；推荐强度必须给（Strong/Worth exploring/Speculative）
4. 闭环三选一：立项（to-spec，TASK 类型）/ 拒绝+ADR / 暂不处理（记录原因）

## 硬性边界

1. **本命令不改代码**——改进一律经需求池立项后走正常 flow
2. 拒绝候选项时若理由 load-bearing，必须落 ADR 防重提
3. 扫描范围以 git 热点为锚（YAGNI），不做全库地毯式清点

## 相关

- 执行正文：`phases/15-arch-scan.md`
- ADR 门禁与术语表：`helpers/domain-glossary.md`
- 立项入口：`skills/dev-flow-to-spec/`
