---
name: dev-flow:to-spec
description: "Use when the user brings a requirement, feature idea, bug report, or external issue that should enter the project requirements pool instead of starting an implementation flow immediately. Publishes requirements into requirements/ with atomic ID assignment and structured PRD/STATUS. Triggers: '入池', '新需求', '记录需求', '需求池', '发布需求', 'to-spec', 'requirement pool'. Skip for: implementation requests for requirements already in the pool (go straight to the corresponding phase)."
version: "3.0.0"
phase_index_ref: "phases/_index.yaml#01"
---

# dev-flow:to-spec — 需求入池发布器

> 泛化自 OSAT-X 主仓 to-spec skill。定位：把口头/Issue/聊天里的需求变成池内正式条目；
> **不启动实施**（实施走 /dev-flow:quick|standard|full，phase 01 从池拾取）。
> 前提：项目 `requirements_pool: true` 且已 `init-pool.sh` 初始化。

## 何时用

- 用户带来新需求/功能想法/缺陷报告，且项目启用了需求池
- 外部 Issue/飞书/邮件需求要收编进池（外部只是来源，不形成第二真相）
- 需求状态或 AC 发生变更需要登记事件

## 流程

### Step 1: 澄清最小集（缺则问，1 轮收敛）

- 一句话问题陈述 + 期望结果
- 条目类型（EPIC/FEATURE/TASK/BUG）与优先级（P0/P1/P2）
- 依赖与父需求（若有）

### Step 2: 入池（脚本原子执行，不手写目录）

```bash
bash .claude/skills/dev-flow/modules/requirements/new-requirement.sh "<标题>" <TYPE> <PRIORITY> <父REQ|无> <DRAFT|AC_PENDING> <slug>
```

新条目初始规格状态默认 `AC_PENDING`（agent 已按用户口述形成规格主体）；
仅当信息明显不全时用 `DRAFT`。**不要**用 `READY`——那是人工确认后的状态。

### Step 3: 填充 PRD

编辑 `requirements/REQ-NNN-slug/PRD.md`：

- 完整填写 Problem/Solution/User Stories/BR/FR/DR/IR/NFR 与回滚方案
- AC 写入「AC 建议（待确认）」章节——**只能写建议**
- 「验收标准（已确认）」章节保持为空，除非用户在当前会话明确逐字确认并要求代录

### Step 4: 状态变更走 STATUS 事件（追加式，只增不删）

向 STATUS.md 事件表追加一行（seq 递增）：

```text
| <seq> | <时间+TZ> | spec | <from> | <to> | user:<用户> | <REASON> | 0 | PRD.md |
```

常用 reason_code：`SPEC_DRAFTED` / `AC_PROPOSED` / `SPEC_READY`（仅人工确认后）/
`AC_EDITED` / `SPEC_RETIRED`。

## 硬性边界

1. 正式 AC 只能由人确认后**逐字代录**；agent 不得自行把建议 AC 转正
2. 不改写/删除既有事件行；所有状态变化 = 追加新事件
3. `READY` 状态只能由 `actor=user:...` 的事件进入
4. 一个 REQ 同一时刻只允许一个活跃 flow 拾取（实施前读 STATUS 确认）
5. PLAN/design 文档不得另立 AC 真相；实施 flow 的 AC 只读自 PRD「验收标准（已确认）」

## 收尾

```bash
node .claude/skills/dev-flow/modules/requirements/check-pool.cjs
```

对账必须 PASS（FAIL 即修复）；向用户汇报：入池 ID、看板位置、下一步（等 AC 确认 → READY → 拾取实施）。

## 相关

- 池结构与状态机：`modules/requirements/_meta/schema.md`
- 池使用说明：`modules/requirements/README.md`
- 衔接：phase 01 design（拾取 REQ）、phase 11 commit（STATUS 回写建议）
