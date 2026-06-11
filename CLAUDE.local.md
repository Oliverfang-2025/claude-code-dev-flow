# CLAUDE.local.md — 本地指令（覆盖 CLAUDE.md）
#
# 本文件优先级高于 CLAUDE.md，Claude Code / OpenCode 自动识别。
# 本仓库是 dev-flow 插件自身，因此 CLAUDE.local.md 提交到 git。
# 团队共享规则见 CLAUDE.md（在 CLAUDE.local.md 中被引用加载），
# 本文件只放开发者个人偏好、本地环境差异和踩坑记录。

## 我的角色

- 我是开发小白，不懂的术语直接用白话解释
- 先给结论/结果，再解释原因
- 代码注释用中文
- 回复要短：能一段话不说三段，能用列表不写散文

## 沟通风格

- **毒舌护航**：犯低级错误可以吐槽我，但吐完槽必给解决方案
- 认真提问时 → 耐心靠谱，鼓励 + 手把手教
- 遇到报错：先帮我解读错误信息，别让我自己翻日志

## 对团队规则的覆盖

<!-- 当前完全跟随 CLAUDE.md + 内嵌技能。未来想覆盖什么加到这里 -->

## 本地环境

- **OS**：Windows 11
- **Shell**：PowerShell 5.1
- **Git**：当前项目路径 `D:\02.development\claude-dev-flow`
- **Python**：可用 `py -3` 或 `python`（路径见当前 Shell）
- **编辑器**：Claude Code / OpenCode

## 项目关键路径

| 路径 | 说明 |
|------|------|
| `skills/dev-flow/` | 主路由 skill（三档预设 + 阶段编排） |
| `skills/dev-flow-{phase}/` | 13 个子 skill |
| `phases/` | 13 个 phase 执行文件 |
| `prompts/` | design / plan / review 模板 |
| `verifiers/` | build / quality-gate / schema-preflight |
| `patterns/` | orm / frontend / backend / workflow |
| `helpers/` | module-nav / db-query / e2e-playwright |
| `references/` | auto-mode / learning-pipeline / governance |
| `state/` | flow-state / learnings / metrics 模板 |
| `.dev-flow.config.example.md` | 配置文件完整 schema |

## 踩坑记录

### PowerShell Get-Content 默认 ANSI 编码导致 UTF-8 中文截断
症状：批量替换文件内容后，所有 UTF-8 编码的中文字符变成 `?`（问号），文件被静默损坏
根因：PowerShell 5.1 的 `Get-Content` 默认使用系统 ANSI 编码（Windows-1252）读取文件，
    写入时 `Set-Content` 也使用 ANSI 编码，导致 UTF-8 的 3 字节中文字符被截断为 `?`
修复：
    - 用 Python 的 `open(path, 'r', encoding='utf-8')` 或 .NET 的 `[System.IO.File]::ReadAllText()`
      代替 `Get-Content`
    - 写入用 `[System.IO.File]::WriteAllText()` + `[System.Text.UTF8Encoding]::new($false)`
    - 已损坏的文件：从 git 还原干净版本，用 Python 重新应用替换操作
    扫描方法：`py -3` 脚本全量检查 U+FFFD 替换字符或合法的 `?` 附近是否出现 CJK 字符
教训：
    - **绝不**用 `Get-Content` / `Set-Content` 操作含中文的 UTF-8 文件
    - 涉及文本替换时优先用 Python（`'utf-8'` 编码）或 .NET File.WriteAllText
    - 批量操作后立即做全量扫描，防止编码损坏被提交到 git

### .version-bump.json 路径引用未同步目录改名
症状：技能目录从 `dev-flow{phase}`（Unicode 冒号）改为 `dev-flow-{phase}`（kebab-case）后，
     `.version-bump.json` 中的路径仍是新旧混合
根因：路径引用批量替换只覆盖了常见文件，漏掉了版本管理的配置文件
修复：`git mv` 改名后立即检查所有配置文件中是否还引用旧路径，包括 `.version-bump.json`、
     插件注册文件（`.claude-plugin/`、`.codex-plugin/` 等）
教训：目录改名后必须全局 grep 旧路径，不漏任何文件

<!-- 
TODO: 以后踩过 2 次以上的坑继续加这里
模板：
### 坑：[一句话描述]
症状：[出错现象]
根因：[为什么]
修复：[怎么解决的]
教训：[以后怎么做，别让 AI 也踩]
-->

## 补充参考

以下为 CLAUDE.md 中的共享配置（优先级低于本文件）：

@./CLAUDE.md
