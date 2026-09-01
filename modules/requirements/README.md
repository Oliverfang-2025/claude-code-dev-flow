# 需求池（requirements/）

> `requirements/` 是本项目需求的唯一权威池。外部 Issue、聊天、PLAN 和 Excel 只能作为来源或镜像，不能形成第二套状态或 AC 真相。
> 本池由 dev-flow requirements 模块管理（泛化自 OSAT-X 主仓统一需求池 v2）。

## 使用方式

```bash
# 新增需求（标题必填；类型/优先级/父项/规格状态/slug 可选）
bash .claude/skills/dev-flow/modules/requirements/new-requirement.sh "标签模板客户解析" FEATURE P1 无 AC_PENDING label-template-resolution

# 一致性对账（CI / commit 前可跑）
node .claude/skills/dev-flow/modules/requirements/check-pool.cjs

# 通过 /dev-flow:to-spec 技能把口头/Issue 需求发布进池（agent 只能写 AC 建议，正式 AC 人工确认后逐字代录）
```

## 状态双轨（详见 _meta/schema.md）

- **规格状态**（Spec）：`DRAFT → AC_PENDING → READY`（`RETIRED` 撤销）——AC 是否经人确认
- **交付状态**（Delivery）：`待处理 → … → 已修复/已废弃`——工程进度
- 两者独立；`READY` 且可执行类型（FEATURE/TASK/BUG）才可被实施 flow 拾取
- STATUS.md 是追加式事件日志（只增不删）；PRD/README 中的状态是镜像，漂移以 STATUS 为准

## 并发纪律

- `new-requirement.sh` 内置 `.run.lock` 目录锁（原子 mkdir），ID 分配不会重号
- 实施拾取时先读 STATUS 最新事件确认无人持有；一个 REQ 同一时刻只允许一个活跃 flow

## 需求看板

| ID | 标题 | 类型 | 父需求 | 规格状态 | 交付状态 | 优先级 | 负责人 | 最近更新 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
<!-- BOARD:END -->

> 新增行由 `new-requirement.sh` 自动插入 `<!-- BOARD:END -->` 之前；手工新增将导致 check-pool 对账失败。
