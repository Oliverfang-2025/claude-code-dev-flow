---
name: dev-flow:debug
description: "系统化调试任意 bug：根因调查 + SRE排查树/Five Whys/git bisect + 5语言工具链。独立触发，无需 flow-state，不在 preset chain。Triggers: '/dev-flow:debug', '调试', 'debug', '排错', '排查bug', '报错', '卡住了', '为什么报错'."
version: "3.2.0"
---

# Debug: 系统化调试

> 独立 skill，可随时触发：**不要求 flow-state、不在 preset chain、不占 01-13 phase 编号**。
> 核心：先复现 → 找根因 → 在源头修，禁止"试改到能跑"。
> Iron Law：**没有找到根因就不能提修复。症状修复 = 失败。**

## 前置检查

无前置阶段要求。任何项目、任何阶段、有无 flow-state 都可触发——debug 是独立的调试工具，不依赖 dev-flow 主流程。

## 项目配置

Read `.dev-flow/config.md`，缓存 config（主要为读 `{{config.stack.language}}` 选工具链）。

### skill_base 推断（无 flow-state 时）

debug 常在无活跃 flow-state 时触发。`skill_base` 按优先级推断：

1. flow-state 中存在 `skill_base` → 直接使用
2. 平台默认：Claude Code `.claude/skills/dev-flow/` / Codex `.codex/skills/dev-flow/` / Gemini `gemini-extension.json` / Copilot·Cursor 插件注册路径
3. 均不可用 → 提示用户手动指定

## Required Reading（执行前必读）

1. **核心四阶段**：`{skill_base}/phases/_common.md §error-handling-pattern` — 根因调查 → 模式分析 → 假设测试 → 实施 + Iron Law + 反模式表
2. **补充技法**：`{skill_base}/references/debug-best-practices.md` — SRE 排查树 / Five Whys / git bisect / 橡皮鸭 + 决策表
3. **语言工具**：`{skill_base}/references/debug-language-toolchain.md` — Java / Python / JS-TS / Go / Rust + 通用工具

## 触发后第一步：判断场景

| 用户说的 | 场景 | 首选 |
|---------|------|------|
| "报错" / "异常" / "崩溃" | 有明确错误 | `_common.md` 四阶段 Phase 1（读错误 → 复现）|
| "以前好的现在坏了" | 回归 | git bisect |
| "不知哪坏" / "多组件" | 系统性 | SRE 排查树 |
| "反复出现同类 bug" | 深层 | Five Whys |
| "盯半天没头绪" | 隐蔽 | 橡皮鸭 |
| "慢" / "卡" | 性能 | toolchain 的 profile 章节 |

## 调试六步（执行，v3.2 起含 Step 0）

### Step 0: 构造反馈回路（回路优先——这是本 skill 的核心，其余都是机械操作）

> 来源：泛化自 mattpocock/skills `diagnosing-bugs`。"没有红色可跑的命令就没有下一步"——读代码建理论先于回路存在，正是要防的失败模式。

**回路构造阶梯（从最便宜开始，够用即停）**：

| 级 | 回路 | 适用 |
|---|------|------|
| 1 | 一个失败测试 | 代码层 bug |
| 2 | curl / HTTP 脚本 | 接口层 |
| 3 | CLI 命令 + 快照 diff | 输出结构变化 |
| 4 | headless 浏览器脚本 | 前端交互 |
| 5 | 重放捕获的 trace | 需要真实流量形态 |
| 6 | throwaway harness 包住目标单元 | 单元不可直接驱动 |
| 7 | 属性/随机循环压测 | 边界/竞态类 |
| 8 | bisect harness（自动"checkout X → 跑检查 → 记录"） | "何时引入"型 |
| 9 | 差分循环（新旧版本同输入 diff 输出） | 升级/重构后行为漂移 |
| 10 | HITL 脚本（每步打印状态，人工按下一步） | 兜底 |

**回路四项完成判据（checkbox 硬门，逐项打勾才准进 Step 1）**：

- [ ] **red-capable**：能断言用户的**确切症状**（不是"没崩"级别）
- [ ] **deterministic**：同输入同结果
- [ ] **fast**：秒级返回（分钟级的回路会被跳过，跳过的回路等于没有）
- [ ] **agent-runnable**：一条命令可重跑

**非确定 bug 的目标不是干净复现，是提高复现率**：50% 可调试、1% 不可——循环 100 次并行加压直到可调试。
**Tighten 三问**（回路太慢/太钝时）：能更快吗（pin 时间/seed RNG/隔离 FS）？信号能更尖锐吗？能更确定吗？
确实无法建回路 → 停下明说，列出已试项，向用户要环境/脱敏工件/插桩许可；**禁止无回路进入假设阶段**。

**日志标记纪律**：所有临时插桩日志带唯一前缀 `[DEBUG-<4位随机>]`——结束清理 = 一次 grep，不会留散落日志。

### Step 1: 复现 + 最小化 + 理解系统应该怎么工作

- **稳定复现**：在 Step 0 的回路上跑通确切症状（无法复现 → 回 Step 0 提高复现率，不猜测）
- **最小化**：逐项删除输入/调用方/配置/数据，每删一项重跑回路，直到"每个剩余元素都是 load-bearing"——最小复现直接收缩假设空间，且天然就是回归测试的形状
- **理论模型**：讲清楚系统正常时应如何工作（SRE 排查树 Step 1）——心智模型错了，后续全错

### Step 2: 定位（选技法 + 用工具）

- 按上方场景表 / `debug-best-practices.md` 决策表选技法
- 用 `debug-language-toolchain.md` 的语言工具收集证据（堆栈 / profile / 断点）
- 多组件系统 → SRE 排查树二分定位"哪个组件坏"

### Step 3: 找根因——3-5 个排序可证伪假设（`_common.md` 四阶段核心）

- **先列 3-5 个候选假设再开始验证**（防首因锚定：第一个想到的解释往往吃掉全部注意力）
- 每个假设必须**可证伪**："若 X 是因，则改 Y 后 bug 消失"
- 排序清单**先给用户看一眼再动手**（用户的领域知识可能瞬间重排优先级），但不阻塞——用户不响应就按自己的排序继续
- Phase 1 根因调查：读错误 → 复现 → 检查变更 → 收集证据 → 追踪数据流到**源头**（不在症状处停）
- Phase 2 模式分析：找正常工作的示例对比，识别差异
- Phase 3 假设测试：单变量变更，探针一一对应假设；debugger / 定向日志优先，**禁"log everything and grep"**（性能问题先建 baseline 度量再 bisect——measure first, fix second）

**没有明确根因 → 不进入 Step 4。** 说"我不理解 X"，不要假装知道。

### Step 4: 修复根因（不修症状）

- 创建失败测试（最简复现，自动化）——**先判 seam**：测试必须以真实调用形态复现 bug 模式；seam 太浅（绕过真实调用链直达内部）= 假信心。**"找不到正确 seam"本身就是一个发现**——架构在阻止这个 bug 被锁定，记录下来交给 `/dev-flow:arch-scan`
- 实施单一修复（一次一个变更，不搭便车改进）
- 验证：测试通过？其他测试没坏？问题真解决了？

**修复 3+ 次仍失败 → 停，质疑架构**（`_common.md` Phase 4）。不要继续堆修复。

### Step 5: 防复发 + 记录

- 补回归测试
- Five Whys（如适用）：为什么会发生？流程上如何防止？
- **验证正确的假设写进 commit message**（下一个调试者直接受益）
- 清理全部 `[DEBUG-*]` 插桩日志（grep 断言零残留）

## 何时立刻停下

见 `debug-best-practices.md` 调试反模式 + `_common.md` Red Flags。出现以下任一 → 立刻回到 Step 1：

- "先改改试试"
- "加多个变更跑测试"
- "3+ 次修复失败仍继续修"
- "跳过复现直接修"

## 完成动作

调试结束输出：

- **根因**（WHAT 坏 + WHY，不是"改了什么"）
- **证据**（复现步骤 / 定位过程 / 验证结果）
- **修复**（针对根因，非症状）
- **防复发**（测试 / 监控 / 流程改进）

如有活跃 flow-state，记录到 learning 区；无则建议记入 `.dev-flow/learnings.md`（可选）。

## Gate Conditions

- 根因已明确陈述（WHAT + WHY）
- 有失败测试证明修复有效
- 修复针对根因，非症状
- 防复发措施就位
