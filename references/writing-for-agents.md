# Writing for Agents — dev-flow 文档与提示词写作标准

> 来源：泛化自 mattpocock/skills `writing-for-agents` + superpowers v6.0 `writing-skills`。
> 适用对象：本仓库的一切 agent 可读文档（SKILL.md、phases/、prompts/、references/、checkers 的输出文案）。
> 改任何 phase 提示词/门禁规则前先读本文；PR 审查文档改动时以本文为准绳。

## 1. Pointer 措辞决定触达可靠性

「必读材料挂在弱措辞 pointer 后」= 方差 bug：agent 时读时不读。规则：

- pointer 要同时说明**材料是什么** + **列出触发分支**（什么时候必须去读）
- 一个触发分支一个触发词；同义改写 = 一个分支写两遍（都要列）
- 先磨 pointer 措辞，再考虑把内容内联

## 2. 两种负载预算

| 负载 | 含义 | 对策 |
|------|------|------|
| context load | 常驻上下文，每回合都付 | description/SKILL.md 头部克制；能 disclosed reference 的不内联 |
| cognitive load | 人脑索引成本 | **不是要最小化的成本**——分类清晰、目录自解释是人类能动性的价格 |

## 3. 信息层级三级阶梯

`in-file step`（步骤内嵌）→ `in-file reference`（同文件小节）→ `disclosed reference`（独立文件 + pointer 触达）。

推进式披露的判据：**所有分支都需要的内联；仅部分分支到达的推出去。**
失败模式是 Sprawl：文档单纯太长，每行都活着注意力也会摊薄。

## 4. 完成判据两性

- **clarity**：能分辨 done / not-done。模糊边界招致 premature completion；可见的后续步骤会产生"完成的拉力"
- **demand**：每个修改的 model（字段/命令/路径）都有交代，逼出 legwork。legwork 潜伏在措辞里（"填入正确的表名"），不写成独立步骤

## 5. Leading words 与禁否定式

- 用预训练里已有的紧凑概念作锚（回路/red/棘轮/桥接/桩），最少 token 锚定一整片行为；自造词要付定义 token 的代价
- **禁否定式措辞**：禁止性表述会把被禁行为拖进上下文使其更可得（"别想大象"）。只能正面陈述目标行为——把"不要一次问多个问题"写成"一轮批量抛出整个 frontier"

## 6. 剪枝四则

1. 单一真值源：同一条规则出现两处 = 漂移的开始
2. **环境本身是真值源**：package.json/config/`--help` 查得到的别复述；文档只 cache 环境查不到的（不成文惯例、选择背后的原因、gotcha）
3. 逐行相关性：删掉一行后文档变差才算活行
4. **no-op 猎杀**：默认行为已如此的指令零收益。检验是 model-relative 的——跑文档，不辩论；词打不过默认值就换更强的词

## 7. 失败类型选形式（门禁规则写作）

写门禁/Gate 规则前先判断基线失败类型：

| 失败类型 | 正确形式 | 错误形式 |
|---|---|---|
| 压力下违规（知道但做不到） | 禁令 + 合理化借口对照表 + 红旗信号 | 软指导（prefer/consider） |
| 输出形状错（臃肿/埋 verdict） | **正面配方/契约槽位**（说输出**是**什么、按什么顺序） | 禁令清单（实测会反噬：对抗测试中禁令组无用内容更多） |
| 漏掉必产元素 | 模板里的 REQUIRED 槽位 | 模板旁的 prose 提醒 |
| 行为应随条件变 | 键在可观察谓词上的条件式 | 无条件规则 + 豁免条款（一个 nuance 从句就能把稳定配方劣化到噪声） |

## 8. Micro-Test Wording（措辞先微测再上全场景）

改动 phase 提示词/门禁措辞时：

1. 每次调用一个 fresh-context 样本，**必带无指导对照组**（对照组不犯该错 = 没有要修的东西，停）
2. 每变体 ≥5 次；**方差是指标**（5 次 5 种解释 = 措辞不 binding）
3. **逐条人工读匹配**（模板回声会冒充命中）
4. 措辞迭代不达标 → 回第 7 节换形式，不硬磨措辞

> dev-flow 侧落地：`skill-test-workspace/evals.json` 承接行为评测；改 phases/prompts 的 PR 在描述中附微测结论（几组、对照是否犯该错、方差）。

## 9. Skill 机制备忘

- `description` 只写触发条件，**绝不总结流程**（描述里有流程摘要时 agent 会照描述走而跳过正文——实测会发生）
- 动词优先命名；不堆 @ 链接（force-load 烧上下文）
- model-invoked vs user-invoked 的负载权衡：description = 常驻 context load 换可发现性；两个 skill 共需的引用放系统外普通文件
