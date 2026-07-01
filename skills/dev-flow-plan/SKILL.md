---
name: dev-flow:plan
description: "防幻觉核实 + 产出任务级实施计划。Triggers: '/dev-flow:plan', '做计划', 'plan', '实施计划'. Merge: superpowers:writing-plans v5.1.0 + dev-flow phase 04."
version: "2.3.0"
phase_index_ref: "phases/_index.yaml#04"
---

# Plan: 实施计划

> 合并自 superpowers:writing-plans v5.1.0 + dev-flow phase 04

## 前置检查

- 验证 flow-state 中 Phase 01 (design) = completed
- quick 预设下本阶段前置仅要求 Phase 01 (design) = completed
- standard/full 通道必须先完成 Phase 02 (review) 和 Phase 03 (test-doc)
- 前置不满足 → 提示先做缺失阶段 / 用户确认跳过

## 项目配置

Read `.dev-flow/config.md`，缓存 config。
> **路径解析**：从 flow-state 读取 `skill_base` 字段。所有 `phases/`、`prompts/` 引用使用 `{skill_base}/` 前缀（如 `Read {skill_base}/phases/NN.md`）。

## Part I: 计划编写规范（来自 superpowers:writing-plans）

### 核心假设

写实施计划时假设执行者：
- 是有能力的开发者
- 但对你的工具集和问题域**几乎一无所知**
- 不太懂好的测试设计

→ 文档必须自包含：哪个文件、什么代码、怎么测试、怎么验证、怎么检查文档。

### 范围检查

Spec 涵盖多个独立子系统？→ 应在 design 阶段已分解。
如果未分解 → 建议拆分为多个 plan，每个产出可工作、可测试的软件。

### 文件结构映射（写 task 前必须完成）

在定义 task 之前，先列出所有涉及的文件和职责：

- 每个文件一个清晰职责，通过明确定义的接口通信
- 小而聚焦的文件优于大而杂的文件
- 一起变的文件放一起（按职责分，不按技术层分）
- 现有代码库 → 遵循已有模式。如果你在修改的文件已经臃肿，在 plan 中包含拆分是合理的

这个结构决定 task 分解。每个 task 应产出自包含的、独立有意义的变更。

### Task 粒度

**每步 = 一个动作（2-5 分钟）：**
- "写失败测试" → step
- "跑测试确认失败" → step
- "写最小实现" → step
- "跑测试确认通过" → step
- "提交" → step

### 计划文档头部（必须）

```markdown
# [Feature Name] Implementation Plan

**Goal:** [一句话描述构建什么]

**Architecture:** [2-3 句方法描述]

**Tech Stack:** [关键技术/库]

---
```

### Task 结构

````markdown
### Task N: [Component Name]

**Files:**
- Create: `exact/path/to/file.py`
- Modify: `exact/path/to/existing.py:123-145`
- Test: `tests/exact/path/to/test.py`

- [ ] **Step 1: 写失败测试**

```python
def test_specific_behavior():
    result = function(input)
    assert result == expected
```

- [ ] **Step 2: 跑测试确认失败**

Run: `pytest tests/path/test.py::test_name -v`
Expected: FAIL with "function not defined"

- [ ] **Step 3: 写最小实现**

```python
def function(input):
    return expected
```

- [ ] **Step 4: 跑测试确认通过**

Run: `pytest tests/path/test.py::test_name -v`
Expected: PASS

- [ ] **Step 5: 标记模块完成**

```
# 不在此处执行 git commit
# commit 由 Phase 10 (dev-flow:commit) 统一处理
echo "Module complete: {module-name}"
```
````

### 禁止的占位符

以下都是**计划失败** — 绝不能写：
1. "TBD" / "TODO" / "implement later" / "fill in details"
2. "Add appropriate error handling" / "add validation" / "handle edge cases"（泛指，不带具体代码）
3. "Write tests for the above"（不带实际测试代码）
4. "Similar to Task N"（必须重复代码 — 执行者可能乱序阅读）
5. 描述做什么但不展示怎么做（代码步骤必须有代码块）
6. 引用未在任何 Task 中定义的类型/函数/方法
7. Steps without exact commands and expected output

### 自审清单

写完计划后，对照 spec 检查：

1. **Spec 覆盖度**：浏览 spec 的每个 section/requirement。能指向一个 task 吗？列出缺口。
2. **占位符扫描**：搜索上述禁止模式。修复。
3. **类型一致性**：后面 task 用的函数签名/属性名和前面 task 定义的一致吗？
   - Task 3 叫 `clearLayers()`，Task 7 叫 `clearFullLayers()` → bug

发现问题 → 内联修复。不需要重新自审。
发现 spec requirement 没有 task → 添加 task。

## Part II: Dev-Flow 防幻觉核实

### 执行步骤

Read `{skill_base}/phases/04-plan.md`，按指令执行：

1. **Anti-Hallucination Verification** — Glob/Grep 验证所有文件路径
2. **Generate Implementation Plan** — 基于规范产出任务清单
3. **Dev-Flow Gate Verification** — 文件路径已验证 / DDL 幂等 / 依赖顺序正确
4. **Update Flow State** — Phase 04 → completed
5. **Capture Learning** — 记录计划阶段经验

### 平台适配

无专有工具依赖。所有操作通过 Read/Glob/Grep/Bash 完成。

### 完成动作

Read `{skill_base}/phases/_common.md §update-flow-state`
Read `{skill_base}/phases/_common.md §capture-learning`

输出完成信息 + 建议下一步: `/dev-flow:worktree`
