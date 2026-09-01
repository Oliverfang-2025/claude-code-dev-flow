# 需求池 Schema（泛化版 v2）

- **schema_version**: v2-generalized（泛化自 OSAT-X 主仓统一需求池 v2）

## 1. 需求层级

| 条目类型 | 用途 | 可被执行 agent 拾取 |
| --- | --- | --- |
| `EPIC` | 跨模块业务目标的父需求 | 否；按必选子项汇总 |
| `FEATURE` | 可独立设计、实施和验收的业务能力 | 是 |
| `TASK` | 可独立验证的技术或治理任务 | 是 |
| `BUG` | 可复现并回归验证的缺陷 | 是 |

- 父需求只能是 `EPIC`/`FEATURE`，禁止自引用、循环、悬空引用。

## 2. 规格状态（Spec Status）

| 状态 | 含义 | 可拾取 |
| --- | --- | --- |
| `DRAFT` | 草稿，范围/关键决策未完整 | 否 |
| `AC_PENDING` | 规格主体已形成，AC 等待人确认 | 否 |
| `READY` | 正式 AC 已由人确认 | 可执行类型可拾取 |
| `RETIRED` | 撤销或被替代 | 否 |

## 3. 交付状态（Delivery Status）

`待处理 / PRD评审中 / 计划中 / 修复中 / 待验收 / 待返工 / 阻塞 / 已修复 / 已废弃`

- 当前交付状态 = STATUS.md 最新 `event_type=state` 的 `to`；规格状态 = 最新 `event_type=spec` 的 `to`。
- PRD/README 中的状态是镜像字段；漂移以 STATUS 追加式事件为准（check-pool 对账）。

## 4. AC 信任边界

- agent 可在 PRD 写「AC 建议（待确认）」章节。
- 正式 AC（「验收标准（已确认）」章节）只能由人确认后**逐字代录**；agent 不得自行转正。
- `READY` 的前提是正式 AC 章节存在且至少含一条可验证判定。

## 5. 目录结构

```text
requirements/
├── README.md            # 看板镜像（BOARD:BEGIN/END 锚点）
├── _meta/
│   ├── schema.md        # 本文件（唯一规范源）
│   └── next-id.txt      # 下一个可用 ID（脚本原子推进）
├── _template/           # PRD/STATUS 模板（new-requirement.sh 复制）
├── REQ-NNN-<slug>/
│   ├── PRD.md           # 需求正文（BR/FR/DR/IR/NFR + 回滚）
│   ├── STATUS.md        # 追加式事件日志（只增不删）
│   └── logs/            # 过程日志（可选）
└── _archive/            # 归档（可选；RETIRED/已废弃迁移目标）
```

## 6. 与 dev-flow flow 的衔接

- design doc（phase 01）frontmatter 写 `requirement_id: REQ-NNN`（有池时）。
- flow-state frontmatter 同步记录 `requirement_id`。
- phase 11 完成摘要提示向对应 REQ 的 STATUS.md 追加 `state` 事件（人工执行）。
- 正式 AC 只读自 PRD「验收标准（已确认）」章节；PLAN/design 不得另立 AC 真相。
