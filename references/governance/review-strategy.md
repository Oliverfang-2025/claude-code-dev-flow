# 审查策略：4 视角并行 + 4 档严重等级

> 通用规则 — 适用于所有使用 dev-flow 的项目。
> 项目级真源：`.claude/rules/review-strategy.md`（缺失时降级读本文件）。
> 由 Phase 02（review）加载。

## 适用范围

Phase 02（design review）和 Phase 08a（code-review）的专家评审组织。
核心方法：**4 视角并行 + 4 档严重等级 + 最多 3 轮修复循环**。

## 4 视角并行（dispatch 4 specialist sub-agents）

| 视角 | 关注 | 典型 finding |
|------|------|-------------|
| 架构师 | 分层/依赖/事务边界/可演进性 | 循环依赖、跨层调用、事务过大 |
| 产品经理 | 场景完整/边界/异常/用户体验 | 漏异常分支、动线断裂、状态机死锁 |
| 后端专家 | API 契约/数据模型/并发/性能 | N+1 查询、缺索引、并发竞态 |
| DB/数据专家 | schema/约束/索引/迁移风险 | 缺约束、partial index 漏 WHERE、破坏性 ALTER |

4 个 sub-agent **并行** dispatch（独立 prompt + 独立输出），主审汇总去重。

> code-review（Phase 08a）额外含第 5 视角"质量审计专家"（详见 `skills/dev-flow/SKILL.md`）。

## 4 档严重等级

| 等级 | 含义 | 处理 |
|------|------|------|
| **Critical** | 阻断主链路/数据损坏/安全漏洞 | 必须修复才能通过 |
| **Important** | 影响功能/性能/可维护性 | 必须修复或显式延期（记 ticket） |
| **Minor** | 风格/小优化 | 建议修复，可不阻断 |
| **Praise** | 值得肯定的设计/实现 | 记录，鼓励复用 |

> Praise 档防止"只批评不肯定"导致团队 morale 下降，也帮助识别可复用模式。

## 最多 3 轮修复循环

```
Round 1: 4 视角并行 → 汇总 Critical/Important
   ↓ 修复
Round 2: 复审 Critical/Important 是否解决 → 新发现？
   ↓ 修复
Round 3: 最终核验 → 仍 Critical = 阻断，向用户上报
```

- 第 3 轮仍有 Critical → review `blocked`，向用户提问（不允许无限循环）
- 新发现每轮递减（第 1 轮最多，第 3 轮应趋零），否则说明评审质量有问题

## 汇总输出格式

```
## Phase 02 — Design Review Report (Round N/3)

### Critical (X)
- [架构师] {finding} | 证据 file:line | 建议
- ...

### Important (X)
- ...

### Minor (X)
- ...

### Praise (X)
- ...

Verdict: approved / needs-revision / blocked
Next: 修复 → Round N+1 | approved → Phase 03
```

## 防幻觉联动

评审时核对设计文档 §相关参考的引用清单是否真实存在（联动 `design-plan-anti-hallucination.md`）。
发现引用虚构 → 直接 Critical。

## 反模式

| 反模式 | 正确做法 |
|--------|---------|
| 4 视角串行（慢） | 并行 dispatch |
| 只有 Critical/Minor 两档 | 4 档（含 Important/Praise） |
| 无限修复循环 | 最多 3 轮，第 3 轮 Critical 上报 |
| finding 无证据 | 每条带 file:line 或 design 章节号 |
