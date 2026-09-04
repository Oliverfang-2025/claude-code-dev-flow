# Phase 15 — Arch Scan（架构体检与重构立项，独立命令）

> Trigger: `/dev-flow:arch-scan`
> 这是一个独立命令，不在 preset 主链中；无 flow-state 依赖（产出报告后由用户决定是否立项进需求池）。
> 来源：泛化自 mattpocock/skills `improve-codebase-architecture`。与需求池对偶：to-spec 进需求，arch-scan 清债务。

## Objective

对代码库做一次**只读**架构体检：定位摩擦热点 → 产出候选改进清单（含图示与推荐强度）→ 用户选择 → 深化或立项。**本 phase 不改任何代码。**

## Step-by-Step Instructions

### Step 1: 定范围（YAGNI 判定）

- 用户点名方向（"看看订单模块"）→ 直接采用
- 未点名 → `git log --oneline -200` 找近期提交热点文件（改动最频繁 = 修改成本最高 = 深化收益最大），取 Top 热点区域

### Step 2: 找摩擦（subagent 探索，五类信号）

按 `{{config.paths.backend_src}}` / `{{config.paths.frontend_src}}` 探索热点区域，找：

| # | 摩擦信号 |
|---|---------|
| 1 | 理解一个概念要在多个小模块间跳转（读 A → B → C 才拼出全貌） |
| 2 | 浅模块：接口复杂度 ≈ 实现复杂度（pass-through 白拿一层间接） |
| 3 | 为可测性抽出的纯函数，但真实 bug 藏在调用方式里（局部性缺失） |
| 4 | 耦合跨越了 seam（模块直接伸手进对方内部） |
| 5 | 无法通过现有接口测试（必须搭半个世界才能测一个行为） |

### Step 3: 候选过滤（删除测试）

每个候选改进问一个问题：**想象删掉这个模块/层——**

- 复杂度**消失**了 → 它是 pass-through，候选改成"删掉它"
- 复杂度在 N 个调用点**重现** → 它挣到了自己的位置，候选改成"深化它"（小接口深实现）

不可判定/两者皆非 → 丢弃。

### Step 4: 产出报告（只读产物）

写入 `.reports/arch-scan/{YYYYMMDD-HHmm}.md`，每候选一卡：

```markdown
## 候选 N: <标题>
- Files: <涉及文件>
- Problem: <摩擦证据（对应五类信号哪几条）>
- Solution: <改进方向，一句话>
- Benefits: <以 locality（改动集中）/ leverage（小接口大收益）表述>
- Before/After: mermaid 图或 ASCII 对照
- 推荐强度: Strong | Worth exploring | Speculative
```

末尾给 **Top recommendation**（最多一条 Strong）。报告**不提具体接口设计**——先让用户选方向。

### Step 5: 用户选择后的闭环

- 选中候选 → 用 frontier 提问协议（`phases/01-design.md`）收敛方案细节；满足需求池入池条件的走 `/dev-flow:to-spec` 立项（类型 TASK，标题注明 arch-scan 来源）
- **拒绝候选且理由 load-bearing** → 落 ADR（`helpers/domain-glossary.md` 三条件门禁）——防止下次架构复审重提同一个被否的方案
- 新概念/术语敲定 → 同步进 CONTEXT.md

## Gate Conditions

- 报告存在且每个候选通过删除测试
- 每候选有推荐强度 + Before/After 图
- 用户明确选择了处理方式（立项/深化/拒绝+ADR/暂不处理）后才算完成
