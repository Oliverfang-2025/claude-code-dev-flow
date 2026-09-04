---
name: dev-flow:implement
description: "按计划执行代码修改，每模块编译验证。Triggers: '/dev-flow:implement', '实现', 'implement', '编码'. Merge: superpowers:executing-plans v5.1.0 + subagent-driven-development v5.1.0 + test-driven-development v5.1.0 + dev-flow phase 06."
version: "3.1.0"
phase_index_ref: "phases/_index.yaml#06"
---

# Implement: 代码实现

> 合并自 superpowers:executing-plans + subagent-driven-development + test-driven-development + dev-flow phase 06

## 前置检查

- 验证 flow-state 中 Phase 05 (worktree) = completed
- 前置不满足 → 提示先做 worktree / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

## Part I: 执行模式选择

### 两种模式

1. **Subagent 模式（推荐）** — 每个 task 起新 subagent + 两阶段 review（spec 合规 → 代码质量）
   - 条件：平台支持 Agent() / spawn_agent()、任务可独立执行
2. **内联模式（降级）** — 当前会话按序执行，checkpoint 验证
   - 条件：无 subagent 支持、任务间强耦合

### 模式判定

- 有实施计划？→ 否：先做 design/plan
- 任务大多独立？→ 否（紧耦合）：用内联模式
- 平台支持 subagent？→ 是：用 Subagent 模式 / 否：用内联模式

Subagent 模式更快（subagent 有独立上下文、不污染主会话、两阶段 review 自动化）。内联模式无需 subagent 支持，功能不丢但速度可能变慢。

## Part II: TDD 规范（来自 superpowers:test-driven-development）

### Iron Law

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

写了先于测试的代码 → 删除重写。

**无例外：**
- 不保留为 "参考"
- 不在写测试时 "适配" 它
- 不看它
- 删除就是删除

从测试开始重新实现。

### Red-Green-Refactor 循环

```
RED (写失败测试)
  → Verify RED (确认失败)
    → GREEN (最小实现)
      → Verify GREEN (确认通过)
        → REFACTOR (清理)
          → 重复
```

#### RED — 写失败测试

写一个最小测试展示预期行为。

**Good:**
```typescript
test('retries failed operations 3 times', async () => {
  let attempts = 0;
  const operation = () => {
    attempts++;
    if (attempts < 3) throw new Error('fail');
    return 'success';
  };
  const result = await retryOperation(operation);
  expect(result).toBe('success');
  expect(attempts).toBe(3);
});
```
命名清晰、测真实行为、一件事

**Bad:**
```typescript
test('retry works', async () => {
  const mock = jest.fn()
    .mockRejectedValueOnce(new Error())
    .mockResolvedValueOnce('success');
  await retryOperation(mock);
  expect(mock).toHaveBeenCalledTimes(3);
});
```
命名模糊、测 mock 不测代码

**要求：** 一个行为、命名清晰、用真实代码（mock 只在不可避免时使用）

#### Verify RED — 确认失败（**必须，不可跳过**）

```bash
npm test path/to/test.test.ts
```

确认：
- 测试失败（不是 error）
- 失败消息是预期的
- 失败因为功能缺失（不是拼写错误）

测试直接通过？→ 你在测试已有行为，修测试。
测试报 error？→ 修 error，重新运行直到正确失败。

#### GREEN — 最小实现

写最简单的代码让测试通过。

**Good:**
```typescript
async function retryOperation<T>(fn: () => Promise<T>): Promise<T> {
  for (let i = 0; i < 3; i++) {
    try { return await fn(); }
    catch (e) { if (i === 2) throw e; }
  }
  throw new Error('unreachable');
}
```
刚刚好通过

**Bad:**
```typescript
async function retryOperation<T>(
  fn: () => Promise<T>,
  options?: { maxRetries?: number; backoff?: 'linear' | 'exponential'; onRetry?: (attempt: number) => void }
): Promise<T> { /* YAGNI */ }
```
过度设计

不添加功能、不重构其他代码、不"改进"超出测试要求的部分。

#### Verify GREEN — 确认通过（**必须**）

```bash
npm test path/to/test.test.ts
```

确认：测试通过、其他测试仍通过、输出干净（无 error/warning）。
测试失败？→ 修代码，不修测试。其他测试失败？→ 立即修。

#### REFACTOR — 清理

绿色之后才能：
- 去除重复
- 改善命名
- 提取 helper

保持测试绿色。不加行为。

### 测试质量标准

| 维度 | Good | Bad |
|------|------|-----|
| **最小** | 一个行为。名字有"and"就拆分 | `test('validates email and domain and whitespace')` |
| **清晰** | 名字描述行为 | `test('test1')` |
| **展示意图** | 展示期望的 API | 掩盖代码该做什么 |

### 为什么顺序重要

**"我之后写测试来验证"**

之后写的测试即刻通过。即刻通过证明不了什么：
- 可能测错东西
- 可能测实现而非行为
- 可能遗漏你忘记的边界情况
- 你从没看到它抓住 bug

**"已经手动测了所有边界"**

手动测试是 ad-hoc 的。你觉得自己全测了但：
- 没有测试记录
- 代码变了不能重跑
- 压力下容易忘记
- "我试过能用" ≠ 全面

**"删掉 X 小时的工作是浪费"**

沉没成本谬误。时间已经过去了。你的选择：
- 删掉并用 TDD 重写（X 小时，高置信度）
- 保留并补测试（30 分钟，低置信度，可能有 bug）

保留不可信的代码才是浪费。

### Common Rationalizations

| 借口 | 现实 |
|------|------|
| "太简单不需要测试" | 简单代码也会出 bug。测试 30 秒。 |
| "之后再写测试" | 即刻通过的测试证明不了什么。 |
| "之后的测试达到同样目的" | 之后测试 = "这做了什么？"。先测试 = "这应该做什么？"。 |
| "已经手动测过了" | Ad-hoc ≠ 系统化。没记录，不能重跑。 |
| "删掉 X 小时是浪费" | 沉没成本谬误。保留未验证的代码是技术债。 |
| "保留作参考，先写测试" | 你会适配它。那就是之后测试。删除就是删除。 |
| "需要先探索" | 可以。探索完扔掉，用 TDD 重来。 |
| "测试很难写 = 设计不清晰" | 听测试的。难测 = 难用。 |
| "TDD 会变慢" | TDD 比调试快。务实 = test-first。 |
| "手动测试更快" | 手动证明不了边界。每次改动都要重测。 |
| "现有代码没测试" | 你在改进它。为现有代码加测试。 |

### Red Flags — 停止并重来

- 代码先于测试
- 实现后才加测试
- 测试即刻通过
- 无法解释为什么测试失败
- 测试 "之后" 加
- 为 "就这一次" 找理由
- "已经手动测过了"
- "之后的测试达到同样目的"
- "关键是精神不是仪式"
- "保留作参考" 或 "适配已有代码"
- "已经花了 X 小时，删掉是浪费"
- "TDD 是教条，我在务实"
- "这个情况不同因为..."

**以上全部意味着：删除代码。用 TDD 重来。**

### When Stuck

| 问题 | 解法 |
|------|------|
| 不知道怎么测 | 先写期望的 API 和断言。向用户求助。 |
| 测试太复杂 | 设计太复杂。简化接口。 |
| 必须全部 mock | 代码太耦合。用依赖注入。 |
| 测试设置巨大 | 提取 helper。仍然复杂？简化设计。 |

### 验证清单

完成前检查：

- [ ] 每个新函数/方法有测试
- [ ] 每个测试在实现前看到它失败
- [ ] 每个测试因预期原因失败（功能缺失，不是拼写错误）
- [ ] 写了最小代码让每个测试通过
- [ ] 所有测试通过
- [ ] 输出干净（无 error/warning）
- [ ] 测试用真实代码（mock 只在不可避免时）
- [ ] 边界情况和错误已覆盖

不能全部勾选？→ 你跳过了 TDD。重来。

## Part III: Subagent 执行模式（来自 superpowers:subagent-driven-development）

### 核心原则

- 每个 task 派新 subagent，不继承会话上下文 — 你精确构造他们需要的指令和上下文
- 两阶段 review：spec 合规检查 → 代码质量检查
- 连续执行不停顿 — 不在 task 之间停下来确认。执行所有 task 直到：BLOCKED 状态无法解决、有真正阻碍进度的歧义、或全部完成

### 每个 Task 的执行循环

1. 派 implementer subagent（附完整 task 文本 + 上下文 + **TDD 指令**，**不让 subagent 自己读 plan 文件**）。TDD 指令内容：必须先写测试确认失败（RED），再写最小实现使其通过（GREEN）。测试优先于实现代码，违反则 subagent 产出无效
2. Subagent 有问题 → 回答问题并提供额外上下文，然后重新派发
3. Subagent 完成 → 派 spec reviewer subagent 检查合规性（含 **TDD 检查**：验证测试文件先于实现文件存在，RED→GREEN 顺序正确。TDD 不合规 → 直接退回重做，不走 code quality review）
   - 不合规 → implementer（同一 subagent）修 → spec reviewer 重新审
   - **spec review 未通过时不开始 code quality review（顺序很重要）**
4. Spec 合规 → 派 code quality reviewer subagent
   - 不通过 → implementer 修 → code quality reviewer 重新审
5. 双审通过 → 标记 task 完成

### Subagent 状态处理

| 状态 | 行为 |
|------|------|
| **DONE** | 进入 spec review |
| **DONE_WITH_CONCERNS** | 先读 concerns，判断是否影响正确性或范围。是 → 处理后 review。否（观察性意见如 "文件变大了"）→ 记录，继续 review |
| **NEEDS_CONTEXT** | 提供缺失上下文，重新派发（同一模型） |
| **BLOCKED** | 评估阻塞：缺上下文→补充重派 / 需更强推理→升级模型 / task 太大→拆分 / plan 有错→上报用户。**绝不**忽略上报或用同模型无变化重试 |

### 模型选择策略

用能处理每个角色的最低能力模型，节省成本和加快速度。

- **机械实现 task**（隔离函数、清晰 spec、1-2 文件）→ 快速模型。大多数实现 task 在 spec 良好时是机械性的。
- **集成和判断 task**（多文件协调、模式匹配、调试）→ 标准模型。
- **架构、设计和 review task** → 最强可用模型。

### Red Flags — 禁止

- 在 main/master 分支直接开始（需用户明确同意）
- 跳过 review（spec 合规或代码质量）
- 带着未修复问题继续
- 多个 implementer subagent 并行（文件冲突）
- 让 subagent 自己读 plan 文件（应提供完整文本）
- 跳过场景上下文（subagent 需要理解 task 在哪）
- 忽略 subagent 提问（回答后再让其继续）
- 接受 spec review "差不多"（reviewer 发现问题 = 没完成）
- 跳过重新 review（reviewer 发现问题 → implementer 修 → reviewer 重新审）
- 让 implementer 自审替代实际 review（两者都需要）

## Part IV: 内联执行模式（来自 superpowers:executing-plans）

### 流程

1. **加载计划** — 读取 plan 文件
2. **批判性审查** — 识别问题或疑虑。有疑虑 → 开始前向用户提出。无疑虑 → 创建 TodoWrite 继续
   > **平台适配**：Claude Code 使用 `TodoWrite` 工具；其他平台用本地清单文件（如 `.dev-flow/task-checklist.md`）跟踪状态。
3. **逐 task 执行** — 每个 task 标 in_progress → 严格按步骤执行 → 运行验证 → 标 completed
4. **完成开发** — 所有 task 完成并验证后，进入 merge-verify

### 何时停止求助

**立即停止：**
- 遇到阻塞（缺依赖、测试失败、指令不清）
- 计划有关键缺口导致无法开始
- 不理解某个指令
- 验证反复失败

**宁可求助，不要猜测。**

## Part V: Dev-Flow 模块验证（dev-flow 增量）

### 执行步骤

Read `{skill_base}/phases/06-implement.md`，按指令执行：

1. **Environment Self-Check (Step 0)** — 标准环境自检清单：
   - [ ] worktree 目录存在且可写
   - [ ] 环境变量已加载（.env / config）
   - [ ] 后端端口可连接（curl / health-check）
   - [ ] 前端端口可连接（curl / HTTP 200）
   - [ ] 编译/构建命令可执行（编译通过）
   - [ ] 数据库可连接（ping / query）
   - [ ] Git 工作区干净或已知 dirty 状态
2. **Execute Tasks from Plan** — 按 plan-doc 任务清单逐项执行
   - DDL 优先，按 `{{config.stack.layer_order}}` 定义的层次顺序执行（默认：DDL → 后端 → 前端 → 集成）。以下为 Java/MyBatis 常见顺序作为参考：Domain → Mapper → Service → Controller
   - 每个模块编译验证
3. **Three-Layer Verification Gate** — 任务完整性 / 设计一致性 / 代码正确性
4. **Quality Gate Check** — 4 硬门全过才 commit
5. **Update Flow State** — Phase 06 → completed
6. **Capture Learning** — 记录实现经验

### 图谱工具降级

当 MCP 图谱工具（get_minimal_context / query_graph / detect_changes）不可用时：
→ 跳过图谱辅助步骤，用 `Grep` 替代调用链追踪。

### 平台适配

无专有工具依赖。所有操作通过 Read/Write/Edit/Bash/Glob/Grep 完成。

### 完成动作

Read `{skill_base}/phases/_common.md §update-flow-state`
Read `{skill_base}/phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:code-review`
