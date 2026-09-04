# 状态记录：<标题>

- **ID**: REQ-xxx
- **schema_version**: v2
- **当前交付状态**: 待处理（派生展示字段）
- **当前规格状态**: <规格状态>（派生展示字段）

## 事件日志（结构化，追加式，只增不删）
| seq | timestamp(+TZ) | event_type | from | to | actor | reason_code | attempt | evidence_ref |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | <时间> | state | — | 待处理 | user:<姓名> | CREATED | 0 | PRD.md |
| 2 | <时间> | spec | — | <规格状态> | user:<姓名> | <规格原因码> | 0 | PRD.md |
