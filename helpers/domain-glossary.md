# Domain Glossary + ADR Helper（术语表与决策记录）

> 来源：泛化自 mattpocock/skills `domain-modeling`。
> 被引用：phase 01 design（澄清即落盘）、phase 02/07 review（共享语言）、phase 11 commit（ADR 副产物提示）。
> 产物惰性创建：首个术语/首条决策敲定才建文件，不为流程而流程。

## CONTEXT.md — 项目术语表（根目录，惰性创建）

- **只收本项目特有概念**（业务对象、状态名、口径词）；通用编程概念（timeout、错误类型）不入表。
- 条目格式：

```markdown
## <术语>
<1-2 句定义，直接、可判定>
_Avoid_: <近义词/旧叫法——本项目禁用，防止一词多义>
```

- **Be opinionated**：多词一义时（account / Customer / User）选定一个 canonical 术语，其余全部列入 `_Avoid_`。
- 多上下文仓库（monorepo/多模块）用根 `CONTEXT-MAP.md` 指向各子 `CONTEXT.md`，附上下文间关系（事件流向/共享类型）。
- 会话中四动作：
  1. 术语冲突即时指出（"glossary 定义 X 为 A，你现在的陈述指 B"）
  2. 模糊词当场收敛为 canonical 术语
  3. 用具体边界场景压测领域关系（"Split 后子批继承父批的哪个属性？"）
  4. **代码交叉验证**：用户陈述与代码矛盾时当场摆出双方证据

## ADR — 架构决策记录（docs/adr/，惰性创建）

**三条件门禁（全部满足才建，缺一即跳过）**：

1. **难以逆转**（回退成本高或影响下游一串）
2. **无上下文会令未来读者困惑**（"为什么不用显然的做法？"）
3. **真实权衡的结果**（不是唯一可行解）

ADR 正文可短到 1-3 句：决策 + 为什么 + 被否的替代。价值在"记录决策发生过及为什么"，不在篇幅。

**典型合格项**：架构形态选择、锁死级技术选型、**显式偏离 obvious path**（防止下个工程师"修好"故意为之的设计）。
**典型不合格项**：常规 CRUD 设计、可一行回退的配置、没有备选项的决定。

**触发时机**：
- design 澄清中用户拍板了 load-bearing 的取舍 → 即时落 ADR
- review 否决某方案且理由 load-bearing → 落 ADR 防止重提
- arch-scan 用户拒绝候选项 → 落 ADR（`/dev-flow:arch-scan` 闭环要求）

## 文件格式

```markdown
# ADR-NNN: <决策标题>

- 日期: YYYY-MM-DD
- 状态: accepted
- 背景: <为什么现在要决策>
- 决策: <选了什么>
- 理由: <为什么>；被否替代: <A——因为 X；B——因为 Y>
```

编号从 `docs/adr/` 现有最大号 +1；首条即 ADR-001。
