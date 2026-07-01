# 调试最佳实践（Debugging Best Practices）

> dev-flow v2.3.0 独立调试能力的方法论真源。
> **核心四阶段调试流程见 `phases/_common.md §error-handling-pattern`**（根因调查 → 模式分析 → 假设测试 → 实施），本文件**只补充该流程之外**的技法：SRE 排查树、Five Whys、git bisect、橡皮鸭调试。
> 国内外最佳实践整合；各语言调试工具见 `debug-language-toolchain.md`。

## 核心原则（不可妥协）

> 铁律：**没有找到根因就不能提修复。症状修复 = 失败。**（详见 `_common.md §error-handling-pattern` Iron Law）

调试不是"试改到能跑"，而是"理解为什么坏 → 在源头修"。下列所有技法都服务于这两个目标，**不取代**四阶段流程，而是在不同场景下帮你更快走到"根因"。

## 技法 1：SRE 排查树（系统化定位）

来源：Google SRE Book Chapter 12 *Effective Troubleshooting*。

排查树的核心 = 像医生问诊：**先理解系统应该怎么工作，再定位它在哪偏离了预期**，每一步缩小范围（divide and conquer），而不是在同一层面反复试。

| 步骤 | 做什么 | 常见错误 |
|------|--------|----------|
| 1. 理论模型（Theory of Operation） | 先讲清楚系统正常时应如何工作：数据流、组件交互、预期状态 | 跳过这步直接猜，心智模型本身是错的 |
| 2. 问题报告 | 观察实际症状：什么坏、何时、影响范围、报错原文 | 用模糊描述（"它崩了"）替代具体观察 |
| 3. 二分定位 | 在排查树上二分：把系统切成两半，确定问题在哪半 | 全文搜索式乱试，范围不收敛 |
| 4. 根因 | 定位到具体组件 / 行后，用 `_common.md` 四阶段挖根因 | 在症状处停（"加个 null 判断就好了"）|
| 5. 修复 + 反思 | 修根因 + 记录：为什么会发生？如何防止复发？ | 修完不反思，同类 bug 反复出现 |

**关键**：多组件系统（CI → 构建 → 签名；API → 服务 → 数据库）先用此法定位"哪个组件坏"，再进 `_common.md` 四阶段。

## 技法 2：Five Whys（五问法，挖深层根因）

来源：丰田生产系统；软件业广泛用于事后复盘。

对一个问题连续问"为什么"，每一层基于上一层的答案，直到触及**流程 / 系统失效**（不是归咎个人）。

```
问题：生产环境订单重复扣款
为什么 1：支付回调被处理了两次
为什么 2：回调接口没有幂等保护
为什么 3：新增支付渠道时没走幂等 checklist
为什么 4：checklist 根本不存在
为什么 5：团队没有"涉及金额的改动必须 review 幂等"的规范
根因：缺流程规范 → 建立规范（而非只修这一个接口）
```

**最佳实践**：
- 基于事实，不基于猜测
- 涉及有 firsthand knowledge 的一线人员
- 不归咎个人，停在流程 / 系统失效
- "五次"是参考不是教条（简单问题 2-3 次，复杂问题可能 7+ 次）
- 互补鱼骨图（Fishbone）：潜在原因很多时先用鱼骨图组织，再用 Five Whys 深挖

**何时用**：事后复盘 / 反复出现的同类 bug / 想挖"为什么会发生"而非"哪里坏了"。
配合 `_common.md` Phase 1：四阶段找"哪里坏"，Five Whys 找"为什么这里有这个 bug"。

## 技法 3：git bisect（二分定位回归）

Git 内置，软件业标准回归定位法。当 bug 是"以前好的，现在坏了"（回归），用二分法快速定位引入坏行为的 commit。

```bash
git bisect start
git bisect bad              # 当前是坏的
git bisect good <sha>       # 这个旧 commit 是好的
# git 自动 checkout 中间 commit，你测试后标记 good/bad，几轮后定位到元凶 commit
git bisect reset            # 结束，回到原分支
```

**自动化**：`git bisect run <test_cmd>` —— 每个中间 commit 自动跑测试，按返回值标 good/bad，全自动定位（需可稳定复现的测试）。

**何时用**：回归 bug（确定曾经正常）+ 能稳定复现 + commit 历史可线性二分。
**不适用**：全新 bug（无"曾经正常"基线）、无法复现的间歇 bug。

## 技法 4：橡皮鸭调试（Rubber Ducking）

来源：*The Pragmatic Programmer*。

向一个"听众"（橡皮鸭 / 同事 / 自己写下来）**逐行解释**代码应该做什么、实际做什么。表述过程本身常暴露误解。

**为什么有效**：解释迫使你把隐含假设显式化，发现"我以为这里 X，其实这里 Y"。

**何时用**：盯了半天没头绪、感觉"应该对但就是不对"、复杂逻辑里的隐蔽 bug。

## 何时用哪个技法（决策表）

| 场景 | 首选技法 | 配合 |
|------|---------|------|
| 多组件系统，不知哪坏 | SRE 排查树（二分定位）| `_common.md` 四阶段 |
| 回归 bug（以前好的）| git bisect | 可复现测试 |
| 反复出现的同类 bug | Five Whys（挖流程根因）| 事后分析 |
| 盯半天没头绪 | 橡皮鸭调试 | 写下假设 |
| 明确报错 + 单组件 | `_common.md` 四阶段直接走 | 读错误 → 复现 → 根因 |
| 性能问题 | profiling（见 toolchain）| 定位热点再分析 |

## 调试反模式（出现 = 立刻停下）

完整反模式表见 `_common.md §error-handling-pattern` Red Flags。最致命的几个：

- **"先改改试试"** —— 没根因就改 = 症状修复，必复发
- **"加多个变更一起跑测试"** —— 无法隔离哪个起效，还引入新 bug
- **"3+ 次修复还失败仍继续修"** —— 这是架构问题，质疑模式，别再修（见 `_common.md` Phase 4）
- **"跳过复现直接修"** —— 不能稳定复现就无法验证修复有效

## 参考

- Google SRE Book, Chapter 12 *Effective Troubleshooting*：<https://sre.google/sre-book/effective-troubleshooting/>
- Five Whys — Wikipedia：<https://en.wikipedia.org/wiki/Five_whys>
- *The Pragmatic Programmer*（橡皮鸭调试）
- 核心四阶段流程：`phases/_common.md §error-handling-pattern`
- 各语言调试工具：`references/debug-language-toolchain.md`
