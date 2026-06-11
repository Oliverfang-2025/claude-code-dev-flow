# Skill Content Enhancement Implementation Plan

> **For agentic workers:** Execute tasks sequentially. Tasks 2-14 depend on Task 1 (_common.md). Tasks 2-14 are independent of each other and can be parallelized.

**Goal:** Upgrade 13 sub-skill SKILL.md files + _common.md from skeleton outlines (~750 lines total) to complete executable instruction documents (~3190 lines), integrating superpowers methodology (3207 lines source).

**Architecture:** Layered approach 鈥?_common.md as shared foundation (verification + debugging), each SKILL.md self-contained with Part I (methodology) + Part II (dev-flow execution via phases/ reference). Content is markdown documentation, not code.

**Tech Stack:** Markdown editing only. Source files in superpowers plugin cache at `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/`. Target files in dev-flow repo at `D:/02.development/claude-dev-flow/`.

---

## Source Reference Map

Each task reads from a specific superpowers source file and integrates into a specific target file. The source files are:

| Source ID | Path | Lines |
|-----------|------|-------|
| SRC-brainstorming | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/brainstorming/SKILL.md` | 164 |
| SRC-tdd | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/test-driven-development/SKILL.md` | 371 |
| SRC-subagent | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/subagent-driven-development/SKILL.md` | 279 |
| SRC-executing | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/executing-plans/SKILL.md` | 70 |
| SRC-dispatching | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/dispatching-parallel-agents/SKILL.md` | 182 |
| SRC-requesting | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/requesting-code-review/SKILL.md` | 103 |
| SRC-receiving | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/receiving-code-review/SKILL.md` | 213 |
| SRC-finishing | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/finishing-a-development-branch/SKILL.md` | 251 |
| SRC-worktrees | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/using-git-worktrees/SKILL.md` | 215 |
| SRC-writing-plans | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/writing-plans/SKILL.md` | 152 |
| SRC-verification | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/verification-before-completion/SKILL.md` | 139 |
| SRC-debugging | `C:/Users/18059/.claude/plugins/cache/claude-plugins-official/superpowers/5.1.0/skills/systematic-debugging/SKILL.md` | 296 |

---

### Task 1: Enhance _common.md shared layer

**Files:**
- Modify: `phases/_common.md` (142 鈫?~350 lines)

**Sources:** SRC-verification (139 lines), SRC-debugging (296 lines)

- [ ] **Step 1: Read current _common.md**

Read `phases/_common.md` to understand current structure (搂load-learning, 搂capture-learning, 搂update-flow-state, 搂gate-verification, 搂required-reading-pattern, 搂error-handling-pattern, 搂platform-adaptation).

- [ ] **Step 2: Read source files**

Read SRC-verification and SRC-debugging in full.

- [ ] **Step 3: Enhance 搂gate-verification**

After the existing "閫氱敤楠岃瘉娓呭崟" bullet list, add the following subsections (in Chinese, adapting from SRC-verification):

1. **Iron Law** paragraph: "娌℃湁杩愯楠岃瘉鍛戒护灏变笉鑳藉０绉板畬鎴愩€傝繚鍙嶆瑙勫垯鐨勫瓧闈㈡剰涔夊嵆杩濆弽鍏剁簿绁炪€?
2. **Gate Function** 浜旀娴佺▼: IDENTIFY 鈫?RUN 鈫?READ 鈫?VERIFY 鈫?CLAIM
3. **甯歌澹扮О vs 蹇呰璇佹嵁** 瀵圭収琛?(6 rows: Tests pass, Build succeeds, Bug fixed, Requirements met, Regression test works, Agent completed)
4. **Red Flags** 鍒楄〃: 浣跨敤 "should/probably/seems to"銆佸湪楠岃瘉鍓嶈〃杈炬弧鎰忋€乧ommit/push 鍓嶆湭楠岃瘉
5. **Rationalization Prevention** 瀵圭収琛?(8 rows)

Remove "绂佹璺宠繃" and "姣忎釜 Gate 鏉′欢蹇呴』鏈夋槑纭殑閫氳繃/涓嶉€氳繃鍒ゅ畾" 鈥?superseded by the detailed Iron Law and Gate Function.

- [ ] **Step 4: Enhance 搂error-handling-pattern**

Replace the current "### 绯荤粺鍖栬皟璇曪紙鑷寘鍚紝v2.0锛? 5-line outline with the full 4-phase process from SRC-debugging:

1. **Iron Law** paragraph: "娌℃湁鎵惧埌鏍瑰洜灏变笉鑳芥彁淇銆係ymptom fixes are failure."
2. **鍥涢樁娈垫祦绋?*: Root Cause Investigation 鈫?Pattern Analysis 鈫?Hypothesis and Testing 鈫?Implementation
   - Phase 1: Read errors carefully, Reproduce consistently, Check recent changes, Gather evidence in multi-component systems, Trace data flow
   - Phase 2: Find working examples, Compare against references, Identify differences, Understand dependencies
   - Phase 3: Form single hypothesis, Test minimally, Verify before continuing, When you don't know 鈥?say so
   - Phase 4: Create failing test case, Implement single fix, Verify fix, If fix doesn't work (count attempts, 3+ 鈫?question architecture)
3. **3+ 澶辫触瑙勫垯**: 3 娆′慨澶嶅け璐?鈫?STOP 鈫?璐ㄧ枒鏋舵瀯 鈫?鍜岀敤鎴疯璁?4. **Common Rationalizations** 瀵圭収琛?(8 rows)
5. **Quick Reference** 琛?(4 phases x 3 columns)

Keep the existing "### 缁熶竴閿欒澶勭悊" table below 鈥?it's dev-flow specific.

- [ ] **Step 5: Verify _common.md structure**

Confirm all 7 sections are present: 搂load-learning, 搂capture-learning, 搂update-flow-state, 搂gate-verification (enhanced), 搂required-reading-pattern, 搂error-handling-pattern (enhanced), 搂platform-adaptation.

- [ ] **Step 6: Commit**

```bash
git add phases/_common.md
git commit -m "docs: enhance _common.md with full verification and debugging methodology"
```

---

### Task 2: Rewrite dev-flow:design SKILL.md

**Files:**
- Rewrite: `skills/dev-flow-design/SKILL.md` (~60 鈫?~280 lines)

**Sources:** SRC-brainstorming (164 lines)

- [ ] **Step 1: Read source and current file**

Read SRC-brainstorming in full. Read current `skills/dev-flow-design/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with:

```
# Design: 闇€姹傛⒊鐞嗕笌璁捐鏂囨。

> 鍚堝苟鑷?superpowers:brainstorming v5.1.0 + dev-flow phase 01

## 鍓嶇疆妫€鏌?
- flow-state 鏂囦欢瀛樺湪锛堟湰闃舵鍒涘缓鏂扮殑锛?- 鏃犲叾浠栨椿璺?flow-state锛堟垨鐢ㄦ埛纭鏂板缓锛?
## 椤圭洰閰嶇疆

Read `.dev-flow/config.md`锛岀紦瀛?config銆?
## Part I: 闇€姹傛帰绱紙鏉ヨ嚜 superpowers:brainstorming锛?
### 鏍稿績鍘熷垯

1. **绂佹璺冲埌瀹炵幇** 鈥?鍏堝厖鍒嗘帰绱㈢敤鎴锋剰鍥俱€侀渶姹傚拰璁捐
2. **"Too Simple" anti-pattern** 鈥?姣忎釜椤圭洰閮借蛋瀹屾帰绱㈡祦绋嬨€傝璁″彲浠ュ緢鐭紙鐪熸绠€鍗曠殑椤圭洰鍑犲彞璇濓級锛屼絾蹇呴』鍛堢幇骞惰幏寰楁壒鍑?3. **涓嶅亣璁?* 鈥?涓嶇‘瀹氬氨闂?4. **涓嶈繃搴﹁璁?* 鈥?瑙ｅ喅褰撳墠闂锛屼笉棰勬祴鏈潵
5. **1% 鍘熷垯** 鈥?鏈変笉纭畾鐨勫湴鏂瑰氨纭

### 娴佺▼

#### 1. 鎺㈢储椤圭洰涓婁笅鏂?妫€鏌ユ枃浠躲€佹枃妗ｃ€佹渶杩戞彁浜ゃ€?
#### 2. 璇勪及鑼冨洿
濡傛灉璇锋眰鎻忚堪浜嗗涓嫭绔嬪瓙绯荤粺锛堝 "涓€涓寘鍚亰澶┿€佹枃浠跺瓨鍌ㄣ€佽璐瑰拰鍒嗘瀽鐨勫钩鍙?锛夛紝绔嬪嵆鏍囪銆備笉瑕佽姳鏃堕棿缁嗗寲涓€涓渶瑕佸厛鍒嗚В鐨勯」鐩€傚府鍔╃敤鎴峰垎瑙ｄ负瀛愰」鐩細鐙珛鐨勯儴鍒嗘槸浠€涔堛€佸畠浠浣曞叧鑱斻€佸簲璇ユ寜浠€涔堥『搴忔瀯寤猴紵鐒跺悗瀵圭涓€涓瓙椤圭洰璧版甯歌璁℃祦绋嬨€?
#### 3. 閫愪竴鎻愰棶
- 姣忔 **1 涓棶棰?*锛堜笉瑕佷竴娆￠棶澶氫釜锛?- 浼樺厛澶氶€夐锛屽紑鏀惧紡涔熻
- 涓€涓瘽棰橀渶瑕佹繁鍏ュ氨鎷嗘垚澶氫釜闂
- 鑱氱劍鐞嗚В锛氱洰鐨勩€佺害鏉熴€佹垚鍔熸爣鍑?- 鍔熻兘杈圭晫锛堝仛浠€涔?/ 涓嶅仛浠€涔堬級
- 鐢ㄦ埛瑙掕壊鍜屼娇鐢ㄥ満鏅?- 涓庣幇鏈夌郴缁熺殑浜や簰鐐?- 闈炲姛鑳芥€ч渶姹傦紙鎬ц兘銆佸畨鍏ㄣ€佸彲缁存姢鎬э級

#### 4. 鎻愬嚭 2-3 涓柟妗?- 闄勬潈琛″垎鏋愶紙澶嶆潅搴︺€侀闄┿€佹椂闂达級
- 鍏堝憟鐜版帹鑽愭柟妗堝苟璇存槑鐞嗙敱
- 鐢ㄦ埛纭鍚庡啀杩涘叆鏂囨。缂栧啓

#### 5. 鍒嗘鍛堢幇璁捐
- 鎸夊鏉傚害缂╂斁姣忔锛氱畝鍗曠殑鍑犲彞璇濓紝澶嶆潅鐨?200-300 瀛?- 姣忔鍛堢幇鍚庨棶"鍒扮洰鍓嶄负姝㈣繖鏍峰鍚楋紵"
- 瑕嗙洊锛氭灦鏋勩€佺粍浠躲€佹暟鎹祦銆侀敊璇鐞嗐€佹祴璇?- 闅忔椂鍑嗗鍥為€€鍜屾緞娓?
#### 6. 璁捐闅旂鎬?灏嗙郴缁熷垎瑙ｄ负鏇村皬鐨勫崟鍏冿紝姣忎釜鏈夛細
- 涓€涓槑纭洰鐨?- 閫氳繃鏄庣‘瀹氫箟鐨勬帴鍙ｉ€氫俊
- 鍙嫭绔嬬悊瑙ｅ拰娴嬭瘯

瀵规瘡涓崟鍏冿紝鑳藉洖绛旓細瀹冨仛浠€涔堬紵鎬庝箞鐢紵渚濊禆浠€涔堬紵
鑳藉湪涓嶈鍐呴儴瀹炵幇鐨勬儏鍐典笅鐞嗚В瀹冨悧锛熻兘鏀瑰唴閮ㄨ€屼笉鐮村潖娑堣垂鑰呭悧锛?濡傛灉涓嶈兘锛岃竟鐣岄渶瑕佽皟鏁淬€?
#### 7. 鐜版湁浠ｇ爜搴?- 鍏堟帰绱㈠綋鍓嶇粨鏋勶紝閬靛惊宸叉湁妯″紡
- 鐜版湁浠ｇ爜鏈夊奖鍝嶅綋鍓嶅伐浣滅殑闂锛堝鏂囦欢澶ぇ銆佽竟鐣屼笉娓咃級鈫?浣滀负璁捐鐨勪竴閮ㄥ垎鍖呭惈閽堝鎬ф敼杩?- 涓嶆彁璁棤鍏抽噸鏋勶紝鑱氱劍褰撳墠鐩爣

#### 8. Spec 鑷
鍐欏畬璁捐鏂囨。鍚庯紝鐢ㄦ柊瑙嗚妫€鏌ワ細

1. **Placeholder 鎵弿**: 鏈?"TBD"銆?TODO"銆佹湭瀹屾垚绔犺妭銆佹ā绯婇渶姹傦紵淇銆?2. **鍐呴儴涓€鑷存€?*: 鏈夌珷鑺傜浉浜掔煕鐩惧悧锛熸灦鏋勫拰鍔熻兘鎻忚堪涓€鑷村悧锛?3. **鑼冨洿妫€鏌?*: 澶熻仛鐒﹀埌鍗曚釜瀹炴柦璁″垝鍚楋紵杩樻槸闇€瑕佸垎瑙ｏ紵
4. **姝т箟妫€鏌?*: 鏈夐渶姹傝兘琚袱绉嶆柟寮忕悊瑙ｅ悧锛熷鏋滄槸锛岄€変竴涓苟鏄庣‘銆?
鍙戠幇闂 鈫?鍐呰仈淇銆備笉闇€瑕侀噸鏂拌嚜瀹?鈥?淇畬缁х画銆?
#### 9. 鐢ㄦ埛瀹￠槄
Spec 鑷閫氳繃鍚庯紝璇风敤鎴峰闃咃細

> "璁捐鏂囨。宸插啓鍏?`{path}`銆傝鍦ㄥ紑濮嬬紪鍐欏疄鏂借鍒掑墠瀹￠槄锛屽鏈夐渶瑕佷慨鏀圭殑鍦版柟璇峰憡璇夋垜銆?

绛夊緟鐢ㄦ埛鍥炲銆傚鏋滆姹備慨鏀癸紝淇敼鍚庨噸鏂拌繍琛岃嚜瀹°€傜敤鎴锋壒鍑嗗悗鎵嶇户缁€?
### HARD-GATE

鍦ㄨ璁¤幏寰楃敤鎴锋壒鍑嗕箣鍓嶏紝涓嶅緱璋冪敤浠讳綍瀹炴柦 skill銆佸啓浠ｇ爜銆佸垱寤洪」鐩垨閲囧彇浠讳綍瀹炴柦琛屽姩銆?
## Part II: 璁捐鏂囨。浜у嚭锛坉ev-flow 澧為噺锛?
### 鎵ц姝ラ

Read `phases/01-design.md`锛屾寜鎸囦护鎵ц锛?
1. **Initialize Flow State** 鈥?鍒涘缓 `{{config.paths.plan_dir}}YYYYMMDD_NN_xxx-flow-state.md`
2. **Load Design Template** 鈥?Read `prompts/design-template.md`
3. **Write Design Document** 鈥?鎸?13 绔犵粨鏋勪骇鍑鸿璁℃枃妗?4. **Gate Verification** 鈥?13 绔犲畬鏁存€?+ 鍦烘櫙瀹屾暣鎬?+ 鏁版嵁鏍锋湰 + 绾挎鍥?5. **Update Flow State** 鈥?Phase 01 鈫?completed
6. **Capture Learning** 鈥?璁板綍璁捐闃舵缁忛獙

### 闃插够瑙夊崗璁?
- Backend: Read 瀹為檯鏂囦欢纭绫荤鍚嶃€乮mport 璺緞
- Database: 鏌ヨ瀹為檯 DB schema 纭瀛楁鍚?- Frontend: Read 瀹為檯鏂囦欢纭缁勪欢鍚嶃€丄PI 璋冪敤
- 绂佹鍑蹇嗗啓浠ｇ爜寮曠敤

### 浣跨敤妯℃澘

- `prompts/design-template.md` 鈥?13 绔犺璁℃枃妗ｉ鏋?
### 瀹屾垚鍔ㄤ綔

Read `phases/_common.md 搂update-flow-state`
Read `phases/_common.md 搂capture-learning`

杈撳嚭瀹屾垚淇℃伅 + 寤鸿涓嬩竴姝ワ紙preset 鎰熺煡锛夛細
- quick preset 鈫?`/dev-flow:plan`
- standard/full preset 鈫?`/dev-flow:review`
- 鏃?preset 鈫?`/dev-flow:review`
```

- [ ] **Step 3: Verify file structure**

Confirm: frontmatter 鈫?title 鈫?鍓嶇疆妫€鏌?鈫?椤圭洰閰嶇疆 鈫?Part I (闇€姹傛帰绱? 9 姝?checklist, HARD-GATE) 鈫?Part II (鎵ц姝ラ, 闃插够瑙? 妯℃澘, 瀹屾垚鍔ㄤ綔).

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow-design/SKILL.md"
git commit -m "docs: rewrite dev-flow:design with full brainstorming methodology"
```

---

### Task 3: Rewrite dev-flow:implement SKILL.md

**Files:**
- Rewrite: `skills/dev-flow-implement/SKILL.md` (~70 鈫?~400 lines)

**Sources:** SRC-tdd (371 lines), SRC-subagent (279 lines), SRC-executing (70 lines)

- [ ] **Step 1: Read sources and current file**

Read SRC-tdd, SRC-subagent, SRC-executing in full. Read current `skills/dev-flow-implement/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 5 Parts:

**Part I: 鎵ц妯″紡閫夋嫨** 鈥?涓ょ妯″紡锛圫ubagent vs 鍐呰仈锛夛紝鍒ゅ畾娴佺▼鍥撅紙Have plan? 鈫?Tasks independent? 鈫?Subagent support? 鈫?閫夋ā寮忥級銆?
**Part II: TDD 瑙勮寖锛堟潵鑷?test-driven-development锛?* 鈥?Full content including:
- Iron Law: "NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST"
- Red-Green-Refactor 寰幆 with flow diagram (RED 鈫?Verify RED 鈫?GREEN 鈫?Verify GREEN 鈫?REFACTOR 鈫?repeat)
- Each phase with requirements (RED: one behavior, clear name, real code; Verify RED: mandatory, confirm fail not error; GREEN: simplest code, Good/Bad examples; Verify GREEN: mandatory, all tests pass; REFACTOR: clean up only)
- 娴嬭瘯璐ㄩ噺鏍囧噯琛?(Minimal / Clear / Shows intent)
- "Why Order Matters" section (5 anti-patterns with explanations)
- Common Rationalizations 琛?(11 rows, each with Excuse 鈫?Reality)
- Red Flags 鍒楄〃 (13 items 鈥?"Code before test", "Test passes immediately", etc.)
- When Stuck 琛?(4 rows: Don't know how to test, Test too complicated, Must mock everything, Test setup huge)
- Verification Checklist (8 items)

**Part III: Subagent 鎵ц妯″紡锛堟潵鑷?subagent-driven-development锛?* 鈥?Full content including:
- 鏍稿績鍘熷垯: 鏂?subagent per task, 涓ら樁娈?review, 杩炵画鎵ц
- Per-task execution loop (implementer 鈫?spec reviewer 鈫?code quality reviewer)
- Subagent 鐘舵€佸鐞嗚〃 (DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT, BLOCKED with specific actions)
- 妯″瀷閫夋嫨绛栫暐 (mechanical 鈫?fast, integration 鈫?standard, architecture 鈫?most capable)
- Red Flags (10 items: never start on main, never skip reviews, never parallel implementers, never let subagent read plan file, etc.)

**Part IV: 鍐呰仈鎵ц妯″紡锛堟潵鑷?executing-plans锛?* 鈥?Flow: load plan 鈫?review critically 鈫?execute tasks 鈫?stop when blocked. When to stop (5 situations).

**Part V: Dev-Flow 妯″潡楠岃瘉** 鈥?Keep existing content from current SKILL.md Part III (Read phases/06-implement.md, environment self-check, task execution order, three-layer verification, quality gate, graph tool fallback, platform adaptation, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm all 5 Parts present. Part II should have Iron Law, full cycle, tables, examples. Part III should have execution loop, status table, model selection, red flags.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow-implement/SKILL.md"
git commit -m "docs: rewrite dev-flow:implement with full TDD + subagent + executing methodology"
```

---

### Task 4: Rewrite dev-flow:code-review SKILL.md

**Files:**
- Rewrite: `skills/dev-flow-code-review/SKILL.md` (~65 鈫?~350 lines)

**Sources:** SRC-requesting (103 lines), SRC-receiving (213 lines), SRC-dispatching (182 lines, partial)

- [ ] **Step 1: Read sources and current file**

Read SRC-requesting, SRC-receiving, SRC-dispatching in full. Read current `skills/dev-flow-code-review/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 4 Parts:

**Part I: 瀹℃煡鍙戣捣锛堟潵鑷?requesting-code-review锛?* 鈥?When to request review (mandatory + optional), How to request (3 steps: get SHAs, dispatch reviewer, act on feedback by severity), Integration with workflows.

**Part II: 鎺ユ敹瀹℃煡鍙嶉锛堟潵鑷?receiving-code-review锛?* 鈥?Full content including:
- 鏍稿績鍘熷垯: 楠岃瘉鍚庡啀瀹炴柦锛屾妧鏈纭€ч珮浜庣ぞ浜よ垝閫?- 鍏鍝嶅簲妯″紡: READ 鈫?UNDERSTAND 鈫?VERIFY 鈫?EVALUATE 鈫?RESPOND 鈫?IMPLEMENT
- 绂佹鐨勫搷搴?(3 examples of forbidden responses + what to do instead)
- 澶勭悊涓嶆竻鏅板弽棣?(stop all implementation, clarify everything first, with example)
- 鏉ユ簮鍖哄垎澶勭悊 (from user: trust but ask unclear scope; from external: verify 5 items before implementing)
- YAGNI 妫€鏌?(grep codebase for actual usage before implementing "proper" solution)
- 瀹炴柦椤哄簭 (clarify 鈫?blocking 鈫?simple 鈫?complex, test each)
- 浣曟椂 Push Back (6 situations with how to push back)
- 姝ｇ‘鎵胯鍙嶉 (3 good examples, 4 forbidden examples, why no thanks)
- 鎺ㄧ炕鑷繁鐨?Push Back (2 good examples, 2 bad examples)

**Part III: 骞惰涓撳璋冨害** 鈥?Brief version referencing dev-flow:review for full details. Only keep the preset-to-experts mapping table (quick: 1, standard: 2-3, full: 4) and agent prompt structure guidelines.

**Part IV: Dev-Flow 浠ｇ爜瀹℃煡鎵ц** 鈥?Keep existing content (Read phases/07-code-review.md, 8-step process, templates, platform adaptation, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm Part II has all receiving-code-review elements: 6-step pattern, forbidden responses, unclear feedback, source handling, YAGNI, implementation order, push back, acknowledgment.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow-code-review/SKILL.md"
git commit -m "docs: rewrite dev-flow:code-review with full requesting + receiving + dispatching methodology"
```

---

### Task 5: Rewrite dev-flow:review SKILL.md

**Files:**
- Rewrite: `skills/dev-flow-review/SKILL.md` (~50 鈫?~250 lines)

**Sources:** SRC-dispatching (182 lines), SRC-requesting (103 lines)

- [ ] **Step 1: Read sources and current file**

Read SRC-dispatching and SRC-requesting. Read current `skills/dev-flow-review/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 3 Parts:

**Part I: 骞惰涓撳璋冨害锛堟潵鑷?dispatching-parallel-agents锛?* 鈥?Full content including:
- 鏍稿績鍘熷垯 (one agent per independent problem domain, concurrent work)
- 浣曟椂浣跨敤 / 涓嶄娇鐢?decision flow
- 璋冨害妯″紡 (4 steps: identify domains, create focused prompts, dispatch in parallel, review and integrate)
- Agent Prompt 璐ㄩ噺鏍囧噯琛?(good vs bad prompts, 4 dimensions)
- Real Example (6 failures across 3 files, 3 agents dispatched in parallel, results)
- Key Benefits (4 items)
- When NOT to use (4 situations)

**Part II: 瀹℃煡鍙戣捣锛堟潵鑷?requesting-code-review锛?* 鈥?Review timing, initiation principles, how to dispatch design reviewers specifically.

**Part III: Dev-Flow 璁捐璇勫鎵ц** 鈥?Keep existing content (Read phases/02-review.md, preset-aware expert selection, review templates, critical auto-fix loop, flow-state update, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm Part I has full dispatching methodology. Part III has preset-aware expert mapping.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow-review/SKILL.md"
git commit -m "docs: rewrite dev-flow:review with full parallel agent dispatch + review methodology"
```

---

### Task 6: Rewrite dev-flow:plan SKILL.md

**Files:**
- Rewrite: `skills/dev-flow-plan/SKILL.md` (~55 鈫?~220 lines)

**Sources:** SRC-writing-plans (152 lines)

- [ ] **Step 1: Read source and current file**

Read SRC-writing-plans. Read current `skills/dev-flow-plan/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: 璁″垝缂栧啓瑙勮寖锛堟潵鑷?writing-plans锛?* 鈥?Full content including:
- 鏍稿績鍋囪 (skilled developer, zero codebase context, weak test design knowledge)
- 鑼冨洿妫€鏌?(multiple subsystems 鈫?split plans)
- 鏂囦欢缁撴瀯鏄犲皠 (before tasks, map all files and responsibilities, design units with clear boundaries)
- Task 绮掑害 (each step = one action, 2-5 minutes, with examples)
- 璁″垝鏂囨。澶撮儴 (Goal / Architecture / Tech Stack template)
- Task 缁撴瀯妯℃澘 (Files + Steps with checkboxes and code blocks + Commit)
- 绂佹鐨勫崰浣嶇 (7 items with specific patterns)
- 鑷娓呭崟 (3 steps: spec coverage, placeholder scan, type consistency)

**Part II: Dev-Flow 闃插够瑙夋牳瀹?* 鈥?Keep existing content (Read phases/04-plan.md, anti-hallucination verification, gate, flow-state, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm Part I has all 7 forbidden placeholder patterns and 3-step self-review checklist.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow-plan/SKILL.md"
git commit -m "docs: rewrite dev-flow:plan with full writing-plans methodology"
```

---

### Task 7: Rewrite dev-flow:worktree SKILL.md

**Files:**
- Rewrite: `skills/dev-flow-worktree/SKILL.md` (~60 鈫?~250 lines)

**Sources:** SRC-worktrees (215 lines)

- [ ] **Step 1: Read source and current file**

Read SRC-worktrees. Read current `skills/dev-flow-worktree/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: Worktree 绠＄悊锛堟潵鑷?using-git-worktrees锛?* 鈥?Full content including:
- 鏍稿績鍘熷垯 (detect existing 鈫?native tools 鈫?git fallback, never fight the harness)
- Step 0: 妫€娴嬪凡鏈夐殧绂?(GIT_DIR != GIT_COMMON check, submodule guard, report branch state, ask consent)
- Step 1a: 鍘熺敓宸ュ叿浼樺厛 (Claude Code: EnterWorktree, other platforms' native tools)
- Step 1b: Git Worktree Fallback 鈥?鐩綍閫夋嫨浼樺厛绾?(4 levels: user preference 鈫?existing local 鈫?existing global 鈫?default .worktrees/), 瀹夊叏楠岃瘉 (git check-ignore, add to .gitignore if needed), 鍒涘缓鍛戒护, 娌欑 fallback
- Step 3: 椤圭洰璁剧疆 (auto-detect: Node.js/Rust/Python/Go + dev-flow config)
- Step 4: 楠岃瘉骞插噣鍩虹嚎 (run tests, report ready)
- Quick Reference 琛?(11 scenarios)
- 甯歌閿欒 (4 items: fighting harness, skipping detection, skipping ignore verification, assuming directory)
- Red Flags (never/always lists)

**Part II: Dev-Flow 鐜鍒濆鍖?* 鈥?Keep existing content (Read phases/05-worktree.md, 6-step process, platform adaptation, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm Step 0 has submodule guard. Step 1b has directory priority (4 levels) and git check-ignore safety.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow-worktree/SKILL.md"
git commit -m "docs: rewrite dev-flow:worktree with full git worktrees methodology"
```

---

### Task 8: Rewrite dev-flow:merge-verify SKILL.md

**Files:**
- Rewrite: `skills/dev-flow-merge-verify/SKILL.md` (~55 鈫?~280 lines)

**Sources:** SRC-finishing (251 lines)

- [ ] **Step 1: Read source and current file**

Read SRC-finishing. Read current `skills/dev-flow-merge-verify/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: 瀹屾垚寮€鍙戝垎鏀紙鏉ヨ嚜 finishing-a-development-branch锛?* 鈥?Full content including:
- Step 1: 楠岃瘉娴嬭瘯 (must pass before presenting options, stop if fail)
- Step 2: 妫€娴嬬幆澧?(GIT_DIR vs GIT_COMMON, 3 states 鈫?different menus)
- Step 3: 纭畾鍩哄噯鍒嗘敮
- Step 4: 鍛堢幇閫夐」 鈥?鏍囧噯 4 閫夐」 (merge locally / push+PR / keep / discard) + 绮剧畝 3 閫夐」 (detached HEAD). No explanation, concise options.
- Step 5: 鎵ц閫夋嫨 鈥?璇︾粏 4 绉嶉€夐」鐨勬墽琛屾楠?
  - Option 1: cd main root 鈫?checkout 鈫?pull 鈫?merge 鈫?verify tests 鈫?cleanup 鈫?delete branch
  - Option 2: push 鈫?create PR (title + summary + test plan) 鈫?**涓嶆竻鐞?worktree**
  - Option 3: report 鈫?涓嶆竻鐞?  - Option 4: **confirm "discard"** 鈫?list what's deleted 鈫?cleanup 鈫?force delete
- Step 6: 娓呯悊宸ヤ綔鍖?鈥?Only Options 1 & 4. Provenance check (.worktrees/ paths 鈫?we clean; other paths 鈫?don't touch). cd main root before worktree remove. Never remove from inside worktree. Run git worktree prune.
- Quick Reference 琛?(4 options x 4 dimensions)
- 甯歌閿欒 (5 items: skip tests, open-ended questions, cleanup worktree for PR, delete branch before worktree, remove from inside worktree)
- Red Flags (never/always lists)

**Part II: Dev-Flow 鍚堝苟楠岃瘉鎵ц** 鈥?Keep existing content (Read phases/09-merge-verify.md, 6-step process where merge and cleanup use Part I's full flow, platform adaptation, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm 4-option menu with exact wording. Provenance check logic. Cleanup only for Options 1 & 4.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow-merge-verify/SKILL.md"
git commit -m "docs: rewrite dev-flow:merge-verify with full finishing-a-development-branch methodology"
```

---

### Task 9: Rewrite dev-flow:verify SKILL.md

**Files:**
- Rewrite: `skills/dev-flow-verify/SKILL.md` (~50 鈫?~180 lines)

**Sources:** SRC-verification (139 lines, partial 鈥?instance for business verification)

- [ ] **Step 1: Read source and current file**

Read SRC-verification. Read current `skills/dev-flow-verify/SKILL.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: 涓氬姟楠岃瘉鍘熷垯锛堟潵鑷?verification-before-completion锛屼笟鍔￠獙璇佸疄渚嬪寲鐗堟湰锛?* 鈥?Including:
- Iron Law: "娌℃湁杩愯楠岃瘉鍛戒护灏变笉鑳藉０绉板畬鎴?
- 涓氬姟楠岃瘉鐨?Gate Function: IDENTIFY 鈫?RUN 鈫?READ 鈫?VERIFY 鈫?CLAIM (adapted for business operations: start services, operate UI, check data)
- 涓氬姟楠岃瘉鐗规湁鐨勫０绉?vs 璇佹嵁瀵圭収琛?(4 rows: 瀹¤璺緞閫氥€佺敤鎴峰姩绾夸笉鏂銆佸墠鍚庣瀵归綈銆佹暟鎹棴鐜?鈥?each with "蹇呴』鏈? and "涓嶅" columns)
- Rationalization Prevention 琛?(3 rows specific to business verification)

**Part II: Dev-Flow 涓氬姟楠岃瘉鎵ц** 鈥?Keep existing content (Read phases/08b-verify.md, execution steps, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm business-specific claims table has 4 rows with concrete evidence requirements.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow-verify/SKILL.md"
git commit -m "docs: rewrite dev-flow:verify with business verification methodology"
```

---

### Task 10: Rewrite dev-flow:e2e SKILL.md

**Files:**
- Rewrite: `skills/dev-flow-e2e/SKILL.md` (~55 鈫?~200 lines)

**Sources:** No direct superpowers source. E2E methodology from dev-flow's own experience + helpers/e2e-playwright-patterns.md.

- [ ] **Step 1: Read current file and references**

Read current `skills/dev-flow-e2e/SKILL.md`. Read `helpers/e2e-playwright-patterns.md` for pattern reference. Read `phases/08-e2e.md`.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: E2E 娴嬭瘯鏂规硶璁?* 鈥?Including:
- 娴嬭瘯浼樺厛绾?(P0/P1/P2 with definitions: P0 core business, P1 important auxiliary, P2 edge cases)
- E2E 缂栧啓鍘熷垯 (5 items: test user behavior not implementation, independent cases, idempotent data, real browser operations, condition-based waiting)
- 10 涓?Playwright 妯″紡鎽樿 (reference helpers/e2e-playwright-patterns.md: toast racing, date serialization, real click, session reuse, form filling, wait for network idle, dropdown select, file upload, iframe handling, multi-tab)
- 澶辫触璇婃柇姝ラ (5 steps: screenshot + console, check network requests, check wait conditions, rerun to confirm flaky, fix + rerun + full regression)

**Part II: Dev-Flow E2E 鎵ц** 鈥?Keep existing content (Read phases/08-e2e.md, 7-stage process, platform adaptation, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm 5 writing principles and 10 Playwright patterns are referenced.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow-e2e/SKILL.md"
git commit -m "docs: rewrite dev-flow:e2e with E2E testing methodology"
```

---

### Task 11: Rewrite dev-flow:commit SKILL.md

**Files:**
- Rewrite: `skills/dev-flow-commit/SKILL.md` (~50 鈫?~150 lines)

**Sources:** No superpowers source. Dev-flow specific.

- [ ] **Step 1: Read current file and phase file**

Read current `skills/dev-flow-commit/SKILL.md`. Read `phases/10-commit.md` for context.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: 鍘熷瓙鎻愪氦鍘熷垯** 鈥?Including:
- 鍒嗙粍绛栫暐 (6 layers in dependency order): .gitignore 鈫?DDL 鈫?鍚庣鏍稿績 (Domain鈫扢apper鈫扴ervice鈫扖ontroller) 鈫?鍓嶇 (API鈫掔粍浠垛啋璺敱) 鈫?闆嗘垚 (閰嶇疆鏂囦欢銆佺幆澧冨彉閲? 鈫?E2E 娴嬭瘯
- 鎻愪氦淇℃伅瑙勮寖: `{type}({scope}): {description}` 鈥?type (feat/fix/refactor/test/docs/chore), scope (妯″潡鍚?from design-doc), description (concise)
- 姣忔鎻愪氦鍓嶆鏌?(4 items): git diff --cached review, no sensitive data, no extra files, compilation passes
- 涓嶈嚜鍔?push 鈥?commit 鍚庢彁绀虹敤鎴风‘璁?
**Part II: Dev-Flow 鎻愪氦鎵ц** 鈥?Keep existing content (Read phases/10-commit.md, execution steps, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm 6-layer grouping strategy and commit message format.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow-commit/SKILL.md"
git commit -m "docs: rewrite dev-flow:commit with atomic commit grouping strategy"
```

---

### Task 12: Modify dev-flow:update SKILL.md

**Files:**
- Modify: `skills/dev-flow-update/SKILL.md` (~40 鈫?~80 lines)

**Sources:** None (minor enhancement).

- [ ] **Step 1: Read current file**

Read current `skills/dev-flow-update/SKILL.md`.

- [ ] **Step 2: Add version check details**

Add after the existing execution steps:
- 鐗堟湰妫€鏌ヨ缁嗘祦绋? Read package.json version 鈫?git fetch tags 鈫?compare 鈫?show CHANGELOG if newer
- CHANGELOG 灞曠ず瑙勫垯: 鏄剧ず鏈€杩?3 涓増鏈殑鍙樻洿鎽樿
- 鏈湴鏁版嵁淇濈暀: git pull 涓嶄細瑕嗙洊 `.dev-flow/learnings.md` / `.dev-flow/metrics.md` / `.dev-flow/config.md`

- [ ] **Step 3: Commit**

```bash
git add "skills/dev-flow-update/SKILL.md"
git commit -m "docs: enhance dev-flow:update with version check and data preservation details"
```

---

### Task 13: Rewrite dev-flow:submit-learnings SKILL.md

**Files:**
- Rewrite: `skills/dev-flow-submit-learnings/SKILL.md` (~45 鈫?~120 lines)

**Sources:** SRC-writing-skills (655 lines, simplified extraction)

- [ ] **Step 1: Read current file and reference**

Read current `skills/dev-flow-submit-learnings/SKILL.md`. Read `references/learning-pipeline.md` for context.

- [ ] **Step 2: Rewrite the file**

Keep the frontmatter unchanged. Replace the body with 2 Parts:

**Part I: 缁忛獙鎻愬彇鍘熷垯** 鈥?Including:
- 鎻愬彇瑙﹀彂鏉′欢 (4 items: 鈮?0 min root cause, plan vs actual deviation, new business rule/pattern discovered, subagent fallback triggered)
- 鎻愬彇鏍煎紡: `| {phase-NN} | {YYYY-MM-DD} | {涓€鍙ヨ瘽缁忛獙} | {瑙﹀彂鍦烘櫙} | {棰勯槻鎺柦} |`
- 鍘婚噸瑙勫垯 (4 cases): same semantics 鈫?skip, partial overlap 鈫?merge with new details, fully new 鈫?append, conflict 鈫?new replaces old (keep old summary in history)
- 涓嶇‖鍑? "娌′粈涔堢壒鍒殑" 鈫?涓嶈褰曪紙鍨冨溇鏁版嵁绋€閲婂ソ鏁版嵁锛?
**Part II: Dev-Flow 瀛︿範鎻愪氦鎵ц** 鈥?Keep existing content (Read phases/12-submit-learnings.md, PR creation flow, completion action).

- [ ] **Step 3: Verify file completeness**

Confirm 4 trigger conditions and 4 dedup rules are present.

- [ ] **Step 4: Commit**

```bash
git add "skills/dev-flow-submit-learnings/SKILL.md"
git commit -m "docs: rewrite dev-flow:submit-learnings with experience extraction principles"
```

---

### Task 14: Modify dev-flow:test-doc SKILL.md

**Files:**
- Modify: `skills/dev-flow-test-doc/SKILL.md` (~50 鈫?~80 lines)

**Sources:** None (format alignment only).

- [ ] **Step 1: Read current file**

Read current `skills/dev-flow-test-doc/SKILL.md`.

- [ ] **Step 2: Align format**

Ensure the file follows the unified template structure (frontmatter 鈫?title 鈫?鍓嶇疆妫€鏌?鈫?椤圭洰閰嶇疆 鈫?Part I/II 鈫?瀹屾垚鍔ㄤ綔). Add any missing sections from the template. Content is essentially unchanged 鈥?this is format alignment only.

- [ ] **Step 3: Commit**

```bash
git add "skills/dev-flow-test-doc/SKILL.md"
git commit -m "docs: align dev-flow:test-doc format with unified template structure"
```

---

## Plan Self-Review

**1. Spec coverage check:**

| Spec Section | Task |
|---|---|
| 搂3 Integration principles | Applied in all tasks |
| 搂4 _common.md | Task 1 |
| 搂5.1 design | Task 2 |
| 搂5.2 review | Task 5 |
| 搂5.3 plan | Task 6 |
| 搂5.4 worktree | Task 7 |
| 搂5.5 implement | Task 3 |
| 搂5.6 code-review | Task 4 |
| 搂5.7 e2e | Task 10 |
| 搂5.8 verify | Task 9 |
| 搂5.9 merge-verify | Task 8 |
| 搂5.10 commit | Task 11 |
| 搂5.11 update | Task 12 |
| 搂5.12 submit-learnings | Task 13 |
| 搂5.13 test-doc | Task 14 |
| 搂7 Unchanged files | Not touched 鉁?|
| 搂8 Implementation order | Task 1 first, then 2-14 鉁?|

**2. Placeholder scan:** No TBD, TODO, "implement later", or vague descriptions. Each task has specific content items listed.

**3. Type consistency:** All file paths use consistent notation (`skills/dev-flow-{phase}/SKILL.md` format). Source references use consistent SRC-* IDs defined in the source map.

No gaps found. Plan is complete.
