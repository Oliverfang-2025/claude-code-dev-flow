# Dev-Flow Multi-Platform Plugin Design

**Date**: 2026-05-14
**Status**: Approved
**Scope**: Restructure claude-dev-flow into a multi-platform plugin following superpowers architecture, with superpowers skill content incrementally merged into dev-flow sub-skills.

## Motivation

dev-flow 褰撳墠浠呭湪 Claude Code 涓彲鐢紝瀹夎鏂瑰紡涓鸿剼鏈鍒躲€傜洰鏍囨槸鍙傜収 superpowers 椤圭洰鏋舵瀯锛屽皢 dev-flow 閲嶆瀯涓猴細

1. **澶氬钩鍙版彃浠?* 鈥?鏀寔 Claude Code銆丆odex CLI/App銆丆ursor銆丟emini CLI銆丱penCode銆丆opilot CLI 鍏?6 涓钩鍙?
2. **澶?skill 鏋舵瀯** 鈥?浠庡崟涓ぇ skill 鎷嗗垎涓?15+ 鐙珛 skill锛堜富鎺?+ 瀛?skill锛?
3. **鑷寘鍚秴闆?* 鈥?澧為噺鍚堝苟 superpowers 鐨?skill 鍐呭锛屽畨瑁呭悗涓嶄緷璧?superpowers
4. **npm 瀹夎涓轰富** 鈥?涓€琛屽懡浠ゅ畨瑁咃紝鍚勫钩鍙拌嚜鍔ㄨ瘑鍒?

## Decisions

| # | 鍐崇瓥 | 閫夋嫨 | 鐞嗙敱 |
|---|------|------|------|
| D1 | 浠ｇ爜缁勭粐 | 鍗曚粨搴撳叏骞冲彴 | 鍜?superpowers 涓€鑷达紝缁存姢鎴愭湰浣?|
| D2 | 瀹夎鏂瑰紡 | npm 瀹夎涓轰富 | 鍚勫钩鍙版彃浠跺競鍦烘渶鍏煎 |
| D3 | skill 缁撴瀯 | 澶?skill 鎷嗗垎 | 姣忎釜 phase 鐙珛 skill锛屽彲鍗曠嫭瑙﹀彂 |
| D4 | 鎷嗗垎绮掑害 | 鎸夌嫭绔嬪姛鑳芥媶锛垀10-12 涓?skill锛?| 涓?superpowers 瀵归綈锛屽彲鐙珛瑙﹀彂 |
| D5 | 涓绘帶 skill | 淇濈暀璺敱鍣?+ flow-state | dev-flow 鏈変弗鏍?phase 渚濊禆鍜岃法浼氳瘽缁仛闇€姹?|
| D6 | flow-state | 缁х画鐢?markdown 鏂囦欢 | 闇€瑕佽法浼氳瘽鎸佷箙鍖栨柇鐐圭画鍋?|
| D7 | 鍏变韩鍐呭 | 淇濈暀椤跺眰 phases/prompts/ 鍏变韩搴?| 鍚?skill 閫氳繃 Read 寮曠敤锛屼笉閲嶅 |
| D8 | superpowers 鍚堝苟 | 澧為噺宓屽叆瀵瑰簲瀛?skill | 涓嶄骇鐢熻繍琛屾椂渚濊禆锛岃嚜鍖呭惈 |
| D9 | 鐗堟湰绠＄悊 | 鐓ф惉 superpowers bump-version.sh | 缁熶竴绠＄悊澶氭枃浠剁増鏈彿 |
| D10 | 鍙戝竷娓犻亾 | 淇濇寔 gitee 鍗曚粨搴?| 鐢ㄦ埛宸叉湁浠撳簱鍜屼娇鐢ㄤ範鎯?|
| D11 | 鐗堟湰鍙?| 浠?2.0.0 璧疯烦 | 鏋舵瀯绾ч噸澶ч噸鏋?|

## Directory Structure

```
claude-dev-flow/
鈹溾攢鈹€ package.json                          鈫?npm 鍏ュ彛锛坣ame: "claude-code-dev-flow"锛?
鈹溾攢鈹€ .version-bump.json                    鈫?鐗堟湰鍚屾閰嶇疆
鈹溾攢鈹€ CLAUDE.md                             鈫?@寮曠敤 skills/using-dev-flow/SKILL.md
鈹溾攢鈹€ GEMINI.md                             鈫?@寮曠敤 skills/using-dev-flow/SKILL.md + gemini-tools.md
鈹溾攢鈹€ AGENTS.md                             鈫?@寮曠敤 skills/using-dev-flow/SKILL.md + codex-tools.md
鈹溾攢鈹€ gemini-extension.json                 鈫?Gemini CLI 鎻掍欢娉ㄥ唽
鈹溾攢鈹€ README.md
鈹溾攢鈹€ LICENSE
鈹溾攢鈹€ CHANGELOG.md
鈹?
鈹溾攢鈹€ .claude-plugin/
鈹?  鈹斺攢鈹€ plugin.json                       鈫?Claude Code 鎻掍欢娉ㄥ唽
鈹溾攢鈹€ .codex-plugin/
鈹?  鈹斺攢鈹€ plugin.json                       鈫?Codex 鎻掍欢娉ㄥ唽
鈹溾攢鈹€ .cursor-plugin/
鈹?  鈹斺攢鈹€ plugin.json                       鈫?Cursor 鎻掍欢娉ㄥ唽
鈹溾攢鈹€ .opencode/
鈹?  鈹斺攢鈹€ INSTALL.md                        鈫?OpenCode 瀹夎璇存槑
鈹溾攢鈹€ .github/
鈹?  鈹斺攢鈹€ copilot-instructions.md           鈫?Copilot CLI 鍏ュ彛
鈹?
鈹溾攢鈹€ skills/
鈹?  鈹溾攢鈹€ using-dev-flow/
鈹?  鈹?  鈹溾攢鈹€ SKILL.md                      鈫?寮曞 skill锛堢被浼?using-superpowers锛?
鈹?  鈹?  鈹斺攢鈹€ references/
鈹?  鈹?      鈹溾攢鈹€ codex-tools.md
鈹?  鈹?      鈹溾攢鈹€ copilot-tools.md
鈹?  鈹?      鈹斺攢鈹€ gemini-tools.md
鈹?  鈹溾攢鈹€ dev-flow/SKILL.md                 鈫?涓绘帶锛氳矾鐢?+ flow-state + 涓夋。棰勮
鈹?  鈹溾攢鈹€ dev-flow:design/SKILL.md          鈫?Phase 01
鈹?  鈹溾攢鈹€ dev-flow:review/SKILL.md          鈫?Phase 02
鈹?  鈹溾攢鈹€ dev-flow:test-doc/SKILL.md        鈫?Phase 03
鈹?  鈹溾攢鈹€ dev-flow:plan/SKILL.md            鈫?Phase 04
鈹?  鈹溾攢鈹€ dev-flow:worktree/SKILL.md        鈫?Phase 05
鈹?  鈹溾攢鈹€ dev-flow:implement/SKILL.md       鈫?Phase 06
鈹?  鈹溾攢鈹€ dev-flow:code-review/SKILL.md     鈫?Phase 07
鈹?  鈹溾攢鈹€ dev-flow:e2e/
鈹?  鈹?  鈹溾攢鈹€ SKILL.md                      鈫?Phase 08
鈹?  鈹?  鈹斺攢鈹€ templates/
鈹?  鈹?      鈹溾攢鈹€ api-chain.spec.js.tmpl
鈹?  鈹?      鈹溾攢鈹€ business-flow.md.tmpl
鈹?  鈹?      鈹溾攢鈹€ operations-manual.md.tmpl
鈹?  鈹?      鈹溾攢鈹€ spec.js.tmpl
鈹?  鈹?      鈹斺攢鈹€ test-plan.md.tmpl
鈹?  鈹溾攢鈹€ dev-flow:verify/SKILL.md          鈫?Phase 08b
鈹?  鈹溾攢鈹€ dev-flow:merge-verify/SKILL.md    鈫?Phase 09
鈹?  鈹溾攢鈹€ dev-flow:commit/SKILL.md          鈫?Phase 10
鈹?  鈹溾攢鈹€ dev-flow:update/SKILL.md          鈫?Phase 11
鈹?  鈹斺攢鈹€ dev-flow:submit-learnings/SKILL.md鈫?Phase 12
鈹?
鈹溾攢鈹€ phases/                               鈫?鍏变韩鎵ц鎸囦护锛堝悇 skill 閫氳繃 Read 寮曠敤锛?
鈹溾攢鈹€ prompts/                              鈫?鍏变韩妯℃澘
鈹溾攢鈹€ verifiers/                            鈫?鍏变韩楠岃瘉鍣?
鈹溾攢鈹€ patterns/                             鈫?鍏变韩妯″紡
鈹溾攢鈹€ helpers/                              鈫?鍏变韩宸ュ叿
鈹溾攢鈹€ state/                                鈫?鍏变韩鐘舵€佹ā鏉?
鈹溾攢鈹€ references/                           鈫?鍏变韩鍙傝€冩枃妗?
鈹?
鈹溾攢鈹€ scripts/
鈹?  鈹溾攢鈹€ bump-version.sh                   鈫?鐗堟湰鍚屾
鈹?  鈹溾攢鈹€ doctor.sh                         鈫?鐜璇婃柇
鈹?  鈹溾攢鈹€ install.sh                        鈫?Claude Code 瀹夎锛堝吋瀹癸級
鈹?  鈹斺攢鈹€ install.ps1                       鈫?Windows 瀹夎锛堝吋瀹癸級
鈹?
鈹溾攢鈹€ hooks/
鈹?  鈹斺攢鈹€ hooks-cursor.json                 鈫?Cursor hooks
鈹斺攢鈹€ assets/                               鈫?锛堟湭瀹炴柦锛夊浘鏍囩瓑璧勬簮
```

## Skill Mapping

| skill name | 鏉ユ簮 | description 瑙﹀彂璇?|
|---|---|---|
| `using-dev-flow` | 鏂板锛堝弬鐓?using-superpowers锛?| 浼氳瘽鍚姩寮曞锛屾暀 AI 浣曟椂璋冪敤鍚?skill |
| `dev-flow` | 鐜版湁 SKILL.md 閲嶆瀯 | `/dev-flow`銆佷笁妗ｉ璁俱€乫low-state 绠＄悊 |
| `dev-flow:design` | commands/design.md + phases/01-design.md + superpowers:brainstorming | "闇€姹傛⒊鐞?銆?璁捐"銆?浠庤璁″紑濮? |
| `dev-flow:review` | commands/review.md + phases/02-review.md + superpowers:requesting-code-review + dispatching-parallel-agents | "璇勫璁捐"銆?design review" |
| `dev-flow:test-doc` | commands/test-doc.md + phases/03-test-doc.md | "鍐欐祴璇曟枃妗?銆?test doc" |
| `dev-flow:plan` | commands/plan.md + phases/04-plan.md + superpowers:writing-plans | "鍋氳鍒?銆?plan"銆?瀹炴柦璁″垝" |
| `dev-flow:worktree` | commands/worktree.md + phases/05-worktree.md + superpowers:using-git-worktrees | "寤?worktree"銆侀殧绂诲紑鍙?|
| `dev-flow:implement` | commands/implement.md + phases/06-implement.md + superpowers:executing-plans + subagent-driven-development + test-driven-development | "瀹炵幇"銆?implement" |
| `dev-flow:code-review` | commands/code-review.md + phases/07-code-review.md + superpowers:requesting-code-review + dispatching-parallel-agents + receiving-code-review | "瀹℃煡浠ｇ爜"銆?code review" |
| `dev-flow:e2e` | e2e-test SKILL.md 閫氱敤鍖?+ phases/08-e2e.md + verifiers/e2e.md | "璺?E2E"銆?娴嬭瘯" |
| `dev-flow:verify` | phases/08b-verify.md + superpowers:verification-before-completion | "楠岃瘉"銆?涓氬姟楠岃瘉" |
| `dev-flow:merge-verify` | phases/09-merge-verify.md + superpowers:finishing-a-development-branch | "鍚堝苟楠岃瘉"銆?merge" |
| `dev-flow:commit` | phases/10-commit.md + commands/commit.md | "鎻愪氦"銆?commit" |
| `dev-flow:update` | phases/11-update.md + commands/update.md | "鏇存柊 dev-flow" |
| `dev-flow:submit-learnings` | phases/12-submit-learnings.md + superpowers:writing-skills锛堢簿绠€锛?| "鎻愪氦瀛︿範鏁版嵁" |

## Skill Internal Structure

### Sub-skill Unified Template

姣忎釜瀛?skill 鐨?SKILL.md 閬靛惊缁熶竴缁撴瀯锛?

```yaml
---
name: dev-flow:{phase}
description: "{瑙﹀彂璇嶅垪琛▆"
---
```

```markdown
# {Phase 鍚嶇О}

{涓€鍙ヨ瘽姒傝堪}

## 鍓嶇疆妫€鏌?
- 楠岃瘉 flow-state 涓墠缃樁娈?= completed锛坈ode-review 闄ゅ锛?
- 鍓嶇疆涓嶆弧瓒?鈫?鎻愮ず鍏堝仛缂哄け闃舵 / 鐢ㄦ埛纭璺宠繃

## 椤圭洰閰嶇疆
Read .dev-flow/config.md锛岀紦瀛?config

## 鎵ц姝ラ
Read phases/{NN}-{phase}.md锛屾寜鎸囦护鎵ц
鍗犱綅绗︽寜 config 鏇挎崲

## 浣跨敤妯℃澘
{鏈?phase 寮曠敤鐨?prompts/ 鏂囦欢}

## 骞冲彴閫傞厤
{涓撴湁宸ュ叿闄嶇骇瑙勫垯}

## 瀹屾垚鍔ㄤ綔
Read phases/_common.md 搂update-flow-state
Read phases/_common.md 搂capture-learning
杈撳嚭瀹屾垚淇℃伅 + 寤鸿涓嬩竴姝?
```

### using-dev-flow锛堝紩瀵?skill锛?

鍙傜収 superpowers:using-superpowers锛垀120 琛岋級锛屾牳蹇冨唴瀹癸細
1. 骞冲彴妫€娴?鈥?鍔犺浇瀵瑰簲 references/{platform}-tools.md
2. 瑙﹀彂瑙勫垯 鈥?1% 鍘熷垯锛氭湁浠讳綍鍙兘娑夊強寮€鍙戜换鍔″氨妫€鏌?skill
3. skill 浼樺厛绾ц〃 鈥?鎸夊満鏅垪鍑鸿璋冪敤鍝釜 skill
4. 涓夋。棰勮璺敱璇存槑 鈥?quick/standard/full 鍒ゆ柇鏍囧噯
5. 骞冲彴宸ュ叿鏄犲皠 鈥?Agent() 鈫?spawn_agent() 绛夋浛鎹㈣鍒?

### dev-flow锛堜富鎺?skill锛?

浠庣幇鏈?SKILL.md 閲嶆瀯锛?*鍙繚鐣欒矾鐢卞拰 flow-state 绠＄悊**锛?

```
鐢ㄦ埛杈撳叆 鈫?瑙ｆ瀽鍙傛暟 鈫?鍔犺浇 config 鈫?鏌ユ壘/鍒涘缓 flow-state
  鈹?
  鈹溾攢 鏃犲弬 鈫?鎵弿 flow-state 鈫?杩涘害姒傝 / 鎿嶄綔娓呭崟
  鈹溾攢 quick 鈫?璋冪敤 implement 鈫?code-review 鈫?commit
  鈹溾攢 standard 鈫?design 鈫?plan 鈫?worktree 鈫?implement 鈫?code-review 鈫?e2e 鈫?verify 鈫?merge-verify 鈫?commit
  鈹溾攢 full 鈫?design 鈫?review 鈫?test-doc 鈫?plan 鈫?... 鈫?commit
  鈹斺攢 鍗曚釜 phase 鈫?璋冪敤瀵瑰簲瀛?skill
```

### dev-flow:design锛堣璁?skill 绀轰緥锛?

```markdown
# Design: 闇€姹傛⒊鐞嗕笌璁捐鏂囨。

> 鍚堝苟鑷?superpowers:brainstorming v5.1.0 + dev-flow phase 01

## Part I: Brainstorming锛堟潵鑷?superpowers锛?
{brainstorming SKILL.md 鍏ㄦ枃}

## Part II: Design Document锛坉ev-flow 澧為噺锛?
{phases/01-design.md 鍐呭}
- 鍔犺浇 .dev-flow/config.md 娉ㄥ叆鎶€鏈爤
- 浣跨敤 prompts/design-template.md 浜у嚭 13 绔犺璁℃枃妗?
- 鍒涘缓 flow-state 鏂囦欢
```

## Superpowers Merge Mapping

### Skills merged into sub-skills

| superpowers skill | dev-flow 瀛?skill | 鍚堝苟鏂瑰紡 |
|---|---|---|
| `brainstorming` (164 琛? | `dev-flow:design` | 鍏ㄦ枃浣滀负鍓嶅崐娈碉紝dev-flow 13 绔犳ā鏉夸綔涓哄悗鍗婃澧為噺 |
| `writing-plans` (152 琛? | `dev-flow:plan` | 鍏ㄦ枃宓屽叆锛宒ev-flow 闃插够瑙夋牳瀹?+ config 鍗犱綅绗︽浛鎹㈠閲?|
| `using-git-worktrees` (215 琛? | `dev-flow:worktree` | 鍏ㄦ枃宓屽叆锛宒ev-flow 鐜鍒濆鍖?+ config 璺緞澧為噺 |
| `executing-plans` (70 琛? + `subagent-driven-development` (279 琛? + `test-driven-development` (371 琛? | `dev-flow:implement` | 涓変釜 skill 鍚堝苟宓屽叆锛宒ev-flow 妯″潡绾х紪璇戦獙璇?+ verifier 澧為噺 |
| `requesting-code-review` (103 琛? + `dispatching-parallel-agents` (182 琛? | `dev-flow:code-review` + `dev-flow:review` | 骞惰璋冨害閫昏緫宓屽叆涓よ€?|
| `receiving-code-review` (213 琛? | `dev-flow:code-review` | 宓屽叆 code-review skill |
| `finishing-a-development-branch` (251 琛? | `dev-flow:merge-verify` | 鍏ㄦ枃宓屽叆锛宒ev-flow 2 杞?review + 2 杞?E2E 澧為噺 |
| `writing-skills` (655 琛岋紝绮剧畝) | `dev-flow:submit-learnings` | skill 浼樺寲閮ㄥ垎宓屽叆瀛︿範鎻愪氦 |

### Capabilities embedded into shared layer

| superpowers 鑳藉姏 | 宓屽叆浣嶇疆 | 鐞嗙敱 |
|---|---|---|
| `verification-before-completion` (139 琛? | `phases/_common.md 搂gate-verification` | 姣忎釜 phase 閮介渶瑕?|
| `systematic-debugging` (296 琛? | `phases/_common.md 搂error-handling` | 閿欒鍏滃簳 |
| `test-driven-development` (371 琛? | 鍚屾椂宓屽叆 `phases/06-implement.md 搂TDD` | implement 鐨勫瓙娴佺▼ |

### Runtime dependency

```
dev-flow 瀹夎鍚庯細
  鉁?鑷寘鍚?鈥?涓嶉渶瑕?superpowers 宸插畨瑁?
  鉁?鍙笌 superpowers 鍏卞瓨 鈥?skill name 涓嶅悓锛坉ev-flow:design vs brainstorming锛夛紝涓嶅啿绐?
  鉁?鐗堟湰杩借釜 鈥?姣忎釜瀛?skill 鏍囨敞鍚堝苟鐨?superpowers 鐗堟湰锛堝綋鍓?v5.1.0锛?
```

## E2E Skill Incremental Merge

### Source comparison

| 鏉ユ簮 | 琛屾暟 | 鐗圭偣 |
|---|---|---|
| `.claude/skills/e2e-test/SKILL.md` | 1434 | 瀹屾暣鐗堬紝鍚?8 闃舵銆佹櫤鑳芥ā鍧楄瘑鍒€侀摼寮忎緷璧栥€佷細璇濆鐩橀槻鍥炲綊 |
| `e2e-test/SKILL.md` | 1433 | 鍚屼笂锛堜粎 frontmatter 鍜屽瘑鐮佷笉鍚岋級 |
| `verifiers/e2e.md` | ~120 | 绮剧畝鐗堝鍒?|
| `helpers/e2e-playwright-patterns.md` | ~80 | Playwright 妯″紡閫熸煡 |
| `phases/08-e2e.md` | ~100 | Phase 08 鎵ц鎸囦护 |

### Merge strategy

1. **浠?e2e-test SKILL.md 涓轰富浣?*锛?434 琛岋級锛岄€氱敤鍖栧鐞嗭細
   - 鍘绘帀 MES 纭紪鐮?鈫?`{{config.test.*}}` 鍗犱綅绗?
   - 妯″潡鏄犲皠琛?鈫?浠?`config.e2e.module_map` 璇诲彇
   - 瀵嗙爜/URL 鈫?鍙傛暟鍖?
2. **鍘婚噸鍒犻櫎** `verifiers/e2e.md` 鍜?`helpers/e2e-playwright-patterns.md`锛堝唴瀹瑰凡鍖呭惈鍦ㄤ富浣撲腑锛?
3. **phases/08-e2e.md 鐨?Gate + flow-state 閫昏緫** 鈫?鍚堝苟鍒?`dev-flow:e2e` SKILL.md 鏈熬
4. **妯℃澘鏂囦欢** 鈫?绉诲叆 `skills/dev-flow-e2e/templates/`
5. **MES 涓撶敤 playbook**锛坵m-material-zone-e2e-playbook.md 绛夛級鈫?涓嶅悎鍏ワ紝鐣欑粰椤圭洰绾?config 鎵╁睍

### Generalization example

```markdown
# Before (MES hardcoded)
env: { ...process.env, PGPASSWORD: 'yxkj123' }

# After (parameterized)
env: { ...process.env, PGPASSWORD: '{{config.test.db_password}}' }
```

## Multi-Platform Plugin Registration

### .claude-plugin/plugin.json

```json
{
  "name": "dev-flow",
  "version": "2.0.0",
  "description": "13-phase orchestrated dev workflow from design to commit. Self-contained with superpowers methodology built in.",
  "author": { "name": "oneHealer", "url": "https://gitee.com/oneHealer/claude-code-dev-flow" },
  "homepage": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "repository": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "license": "MIT",
  "keywords": ["dev-flow", "workflow", "design", "code-review", "e2e", "commit", "brainstorming", "planning", "tdd", "debugging"],
  "skills": "./skills/",
  "interface": {
    "displayName": "Dev-Flow",
    "shortDescription": "Orchestrated dev workflow from design to commit",
    "longDescription": "Self-contained development pipeline merging superpowers methodology with 13-phase orchestration. Includes brainstorming, TDD, systematic debugging, code review, E2E testing, and atomic commits.",
    "category": "Coding",
    "capabilities": ["Interactive", "Read", "Write"],
    "defaultPrompt": ["I want to build a new feature", "甯垜寮€鍙戜竴涓柊鍔熻兘", "淇釜 bug", "浠庤璁″紑濮?, "瀹屾暣娴佺▼"],
    "websiteURL": "https://gitee.com/oneHealer/claude-code-dev-flow",
    "brandColor": "#4CAF50",
    "logo": "./assets/dev-flow-icon.png"
  }
}
```

### .codex-plugin/plugin.json

鍚?.claude-plugin 缁撴瀯锛宻kills 鎸囧悜 `./skills/`锛宨nterface 鐩稿悓銆?

### .cursor-plugin/plugin.json

```json
{
  "name": "dev-flow",
  "displayName": "Dev-Flow",
  "description": "13-phase orchestrated dev workflow from design to commit",
  "version": "2.0.0",
  "author": { "name": "oneHealer", "url": "https://gitee.com/oneHealer/claude-code-dev-flow" },
  "homepage": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "repository": "https://gitee.com/oneHealer/claude-code-dev-flow",
  "license": "MIT",
  "keywords": ["dev-flow", "workflow", "design", "code-review", "e2e"],
  "skills": "./skills/",
  "agents": "./agents/",
  "hooks": "./hooks/hooks-cursor.json"
}
```

### gemini-extension.json

```json
{
  "name": "dev-flow",
  "description": "13-phase orchestrated dev workflow with built-in superpowers methodology",
  "version": "2.0.0",
  "contextFileName": "GEMINI.md"
}
```

### .opencode/INSTALL.md

瀹夎鍛戒护锛歚{ "plugin": ["dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git"] }`

### .github/copilot-instructions.md

`@./skills/using-dev-flow/SKILL.md` + `@./skills/using-dev-flow/references/copilot-tools.md`

### Platform entry files

| 鏂囦欢 | 鍐呭 |
|---|---|
| `CLAUDE.md` | `@./skills/using-dev-flow/SKILL.md` |
| `GEMINI.md` | `@./skills/using-dev-flow/SKILL.md` + `@./skills/using-dev-flow/references/gemini-tools.md` |
| `AGENTS.md` | `@./skills/using-dev-flow/SKILL.md` + `@./skills/using-dev-flow/references/codex-tools.md` |

### Installation commands

```bash
# Claude Code
claude plugin add dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git

# Codex CLI
codex plugin add dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git

# Gemini CLI
gemini plugin add dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git

# OpenCode 鈥?opencode.json 涓坊鍔?plugin 琛?

# npm 閫氱敤
npm install dev-flow@git+https://gitee.com/oneHealer/claude-code-dev-flow.git

# 鍏煎鏃ф柟寮?
bash scripts/install.sh / powershell scripts/install.ps1
```

### .version-bump.json

```json
{
  "currentVersion": "2.0.0",
  "files": [
    { "path": "package.json", "field": "version" },
    { "path": ".claude-plugin/plugin.json", "field": "version" },
    { "path": ".codex-plugin/plugin.json", "field": "version" },
    { "path": ".cursor-plugin/plugin.json", "field": "version" },
    { "path": "gemini-extension.json", "field": "version" },
    { "path": "skills/dev-flow/SKILL.md", "field": "version", "linePattern": "^version:" },
    { "path": "skills/using-dev-flow/SKILL.md", "field": "version" }
  ],
  "audit": {
    "exclude": [".git/", "node_modules/", "docs/", "assets/"]
  }
}
```

## Shared File Changes

### Modified files (~9)

| 鏂囦欢 | 鏀瑰姩 |
|---|---|
| `phases/_common.md` | 鏂板骞冲彴閫傞厤娈碉紙Skill/AskUserQuestion 鏉′欢鍒嗘敮锛? 宓屽叆 verification-before-completion + systematic-debugging |
| `phases/05-worktree.md` | 鏂板 Step 0 鐜妫€娴嬶紙鍐呰仈 git 鍛戒护锛?|
| `phases/06-implement.md` | 鍥捐氨宸ュ叿闄嶇骇鏍囨敞 + TDD 娈靛祵鍏?|
| `phases/07-code-review.md` | Skill() 鈫?鏉′欢鍒嗘敮 |
| `phases/08-e2e.md` | Skill() 鈫?鏉′欢鍒嗘敮 |
| `phases/08b-verify.md` | AskUserQuestion 鈫?鏉′欢鍒嗘敮 |
| `phases/09-merge-verify.md` | Skill() 鈫?鏉′欢鍒嗘敮 |
| `phases/10-commit.md` | AskUserQuestion 鈫?鏉′欢鍒嗘敮 |
| `phases/12-submit-learnings.md` | AskUserQuestion 鈫?鏉′欢鍒嗘敮 |

### Unchanged shared files

- `phases/01-design.md`銆乣phases/03-test-doc.md`銆乣phases/11-update.md`
- 鍏ㄩ儴 `prompts/*.md`
- 鍏ㄩ儴 `patterns/**/*.md`
- `helpers/module-nav.md`銆乣helpers/db-query.md`
- `state/*.md`
- `references/auto-mode.md`銆乣references/learning-pipeline.md`

## Files to Delete

| 璺緞 | 鍘熷洜 |
|---|---|
| `commands/` | 閫昏緫宸插悎骞跺埌鍚勫瓙 skill |
| `codex/` | 宸叉媶鍒嗚瀺鍏?skills/ + .codex-plugin/ |
| `SKILL.md`锛堟牴鐩綍锛?| 閲嶆瀯涓?skills/dev-flow/SKILL.md |
| `.claude/settings.json` | npm 瀹夎妯″紡涓嶉渶瑕?|
| `.claude/settings.local.json` | 鍚屼笂 |
| `verifiers/e2e.md` | 宸插悎鍏?skills/dev-flow-e2e/ |
| `helpers/e2e-playwright-patterns.md` | 宸插悎鍏?skills/dev-flow-e2e/ |

## Migration Order

```
Phase 1: 楠ㄦ灦鎼缓
  鈫?鐩綍缁撴瀯 + 鎵€鏈?plugin.json + package.json + CLAUDE.md/GEMINI.md/AGENTS.md

Phase 2: 寮曞 skill
  鈫?using-dev-flow/SKILL.md + references/*.md

Phase 3: 涓绘帶 skill
  鈫?閲嶆瀯 SKILL.md 鈫?skills/dev-flow/SKILL.md

Phase 4: 瀛?skill锛堟寜渚濊禆椤哄簭锛?
  鈫?dev-flow:design 鈫?dev-flow:plan 鈫?dev-flow:worktree 鈫?dev-flow:implement
  鈫?dev-flow:review 鈫?dev-flow:code-review
  鈫?dev-flow:test-doc 鈫?dev-flow:e2e 鈫?dev-flow:verify 鈫?dev-flow:merge-verify
  鈫?dev-flow:commit 鈫?dev-flow:update 鈫?dev-flow:submit-learnings

Phase 5: 鍏变韩灞傞€傞厤
  鈫?淇敼 phases/_common.md 绛夊叡浜枃浠剁殑骞冲彴閫傞厤
  鈫?鍒犻櫎搴熷純鏂囦欢/鐩綍

Phase 6: 宸ュ叿閾?
  鈫?bump-version.sh + .version-bump.json
  鈫?鏇存柊 README.md銆丆HANGELOG.md

Phase 7: 楠岃瘉
  鈫?鏈湴 npm install 娴嬭瘯
  鈫?Claude Code 绔埌绔?/dev-flow:quick 娴嬭瘯
```

## Sub-skill Platform Adaptation Summary

| skill | 闇€骞冲彴閫傞厤鐨勪笓鏈夊伐鍏?|
|---|---|
| `dev-flow:design` | `Skill("brainstorming")` 鈫?鐩存帴宓屽叆锛屾棤闇€璋冪敤 |
| `dev-flow:review` | `AskUserQuestion`銆乣Agent()` 骞惰 |
| `dev-flow:plan` | `Skill("writing-plans")` 鈫?鐩存帴宓屽叆 |
| `dev-flow:worktree` | `EnterWorktree` 鈫?`git worktree add` |
| `dev-flow:implement` | `Skill("executing-plans")` 鈫?宓屽叆銆佸浘璋卞伐鍏烽檷绾?|
| `dev-flow:code-review` | `Skill("requesting-code-review")` 鈫?宓屽叆銆乣Agent()` 骞惰 |
| `dev-flow:e2e` | `Skill("e2e-test")` 鈫?宓屽叆銆侀厤缃€氱敤鍖?|
| `dev-flow:verify` | `AskUserQuestion` |
| `dev-flow:merge-verify` | `Skill("finishing-a-development-branch")` 鈫?宓屽叆銆亀orktree 鎿嶄綔 |
| `dev-flow:commit` | `AskUserQuestion`锛堢敤鎴风‘璁ゆ彁浜わ級 |
| `dev-flow:submit-learnings` | `AskUserQuestion`锛坧ush 鍓嶇‘璁わ級 |
| `dev-flow:test-doc` | 鏃犱笓鏈夊伐鍏?|
| `dev-flow:update` | 鏃犱笓鏈夊伐鍏?|

## Superpowers Version Sync Strategy

褰?superpowers 鍙戝竷鏂扮増鏈椂锛?
1. `bump-version.sh` 澧炲姞 `--sync-superpowers <path>` 閫夐」
2. 瀵规瘮姣忎釜鍚堝苟鐐圭殑 diff锛屾爣璁伴渶瑕佹洿鏂扮殑鍐呭
3. 鎵嬪姩 review 鍚庡悎骞讹紙skill 鍐呭闇€閫傞厤 dev-flow 鐨?config 娉ㄥ叆鍜?flow-state 閫昏緫锛?

## .dev-flow/config.md Schema Additions

闇€鏂板浠ヤ笅瀛楁浠ユ敮鎸?e2e 閫氱敤鍖栵細

```yaml
e2e:
  module_map:        # 妯″潡鍚嶇О鍒拌矾寰勭殑鏄犲皠
    鐗╂枡绠＄悊: /mes/md/material
    宸ユ绠＄悊: /mes/pro/step
  test_accounts:     # 娴嬭瘯璐﹀彿鐭╅樀
    - username: admin
      password: "{{env.TEST_ADMIN_PASSWORD}}"
      role: admin
  db_password: "{{env.PGPASSWORD}}"
  api_prefix: /api
```
