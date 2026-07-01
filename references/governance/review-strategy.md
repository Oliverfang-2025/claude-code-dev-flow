# 审查策略：动态专家 + 4 档严重等级

> 通用规则 — 适用于所有使用 dev-flow 的项目。
> 项目级真源：`.claude/rules/review-strategy.md`（缺失时降级读本文件）。
> 由 Phase 02（review）和 Phase 07（code-review）加载。

## 适用范围

Phase 02（design review）和 Phase 07（code-review）的专家评审组织。
核心方法：**动态专家选择 + 4 档严重等级 + 最多 3 轮修复循环**。

## 动态专家并行（dispatch selected specialist sub-agents）

专家不固定全员上，按 **phase × preset × config × 改动面** 动态选子集。选择规则真源：`helpers/expert-selector.md`。

| 类别 | 角色 | 何时启用 |
|------|------|----------|
| 固定基底（02） | CTO + 产品经理 + 架构师 + 质量审计 | 设计评审总派 |
| 固定基底（07） | 架构师 + 质量审计 | 代码审查总派 |
| 技术域 | 后端 / 前端 / 数据库专家 | 按设计涉及层 / `git diff` |
| 运维 | 部署运维专家 | diff 含部署 / 配置 / 迁移 |
| AI 视角 | AI 架构师 / AI 应用 / AI 部署专家 | `config.ai.enabled: true` |

> 各角色详细 focus 见对应 `prompts/review-{role}.md`（产品经理关注场景/边界/动线；架构师关注分层/依赖/事务/可演进；后端关注 API 契约/并发/性能；DB 关注 schema/索引/迁移）。
> quick preset：02 跳过、07 仅 1 视角；standard/full 按上表组合，full 额外多轮交叉验证。

选中的 sub-agent **并行** dispatch（独立 prompt + 独立输出），主审汇总去重。

> code-review（Phase 07）按 `git diff` 动态追加技术域 / devops / AI 专家；合并验证（Phase 08）追加轻量 devops 部署可达性核查（非完整 panel）。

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
Round 1: 动态专家并行 → 汇总 Critical/Important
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
| 专家串行（慢） | 并行 dispatch |
| 只有 Critical/Minor 两档 | 4 档（含 Important/Praise） |
| 无限修复循环 | 最多 3 轮，第 3 轮 Critical 上报 |
| finding 无证据 | 每条带 file:line 或 design 章节号 |
