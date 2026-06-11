---
owner: "oneHealer"
source: "claude-code-dev-flow"
name: dev-flow
description: "Use when user starts a non-trivial development task (new module, refactor, multi-file change) and wants orchestrated workflow from design to commit. Routes by complexity: quick (S, 1-3 files) / standard (M, 4-15 files) / full (L, 16+ files). Triggers: '/dev-flow', '/dev-flow:*', 'orchestrated dev workflow', '浠庤璁″紑濮?, '瀹屾暣娴佺▼'. Skip for: single-line fixes, doc-only changes, exploration questions."
version: "2.1.0"
---

# Dev-Flow: 閫氱敤寮€鍙戝叏娴佺▼缂栨帓

> 浣跨敤 `/dev-flow:{phase}` 瑙﹀彂瀵瑰簲闃舵銆?3 涓?phase锛岄€氳繃 flow-state 鏂囦欢杩借釜杩涘害銆?
> dev-flow v2.0 璧蜂负澶氬钩鍙拌嚜鍖呭惈鎻掍欢锛氶」鐩€氳繃 `.dev-flow/config.md` 娉ㄥ叆宸紓锛屾湰浣撲笉缁戝畾鍏蜂綋鎶€鏈爤锛屽唴缃?superpowers 鏂规硶璁恒€?

## 椤圭洰閰嶇疆鍔犺浇锛堝惎鍔ㄦ椂绗竴姝ワ級

浠讳綍 `/dev-flow:*` 鍛戒护瑙﹀彂鏃讹紝**绗竴姝ュ繀椤?*锛?

1. `Read .dev-flow/config.md`锛堥」鐩牴鐩綍锛?
2. 瑙ｆ瀽 frontmatter锛圷AML锛変负鍙橀噺瀛楀吀 `config`
3. 鍚庣画 Read phase / prompt 鏂囦欢鏃讹紝閬?`{{config.path.to.value}}` 鍗犱綅绗?鈫?鐢?config 鏇挎崲
4. 缂撳瓨瑙ｆ瀽缁撴灉锛屾暣涓細璇濇湡鍐呮湁鏁?
5. **璁板綍 skill 瀹夎璺緞**锛氱‘瀹氭湰 skill 鐨勫畨瑁呮牴鐩綍锛堝嵆鍖呭惈 `phases/`銆乣prompts/` 绛夊瓙鐩綍鐨勭洰褰曪級锛屽啓鍏?flow-state 鐨?`skill_base` 瀛楁銆傚悗缁墍鏈夊瓙 skill 鐨?`Read phases/NN.md`銆乣Read prompts/xxx.md` 绛夊紩鐢ㄥ繀椤讳娇鐢?`{skill_base}/phases/NN.md` 缁濆璺緞锛岀‘淇濆湪 worktree 妯″紡涓嬭矾寰勪笉澶辨晥

### 閰嶇疆缂哄け澶勭悊

| 鎯呭喌 | 琛屼负 |
|------|------|
| `.dev-flow/config.md` 涓嶅瓨鍦?| 寮曞鐢ㄦ埛澶嶅埗 `.dev-flow.config.example.md` 淇敼 |
| 蹇呭～瀛楁缂哄け锛坧roject / stack / build / paths锛墊 鍒楀嚭缂哄け瀛楁 鈫?鍚戠敤鎴锋彁闂?|
| 鍗犱綅绗﹀紩鐢ㄦ湭瀹氫箟瀛楁 | 璀﹀憡 + 鐢?`<MISSING:foo.bar>` 鏇挎崲缁х画 |

瀹屾暣 schema 瑙佸悓鐩綍 `.dev-flow.config.example.md`銆?

## 涓夋。棰勮璺敱

| 棰勮 | 閫傜敤 | 璺戝摢浜?Phase | 鍏ュ彛 |
|------|------|------------|------|
| **quick** | S锛?-3 鏂囦欢 / 宸茬煡妯″紡 | 01 鈫?04 鈫?05 鈫?06 鈫?07 鈫?10 | `/dev-flow:quick` |
| **standard** | M锛?-15 鏂囦欢 / 1-2 妯″潡 | 01 鈫?02 鈫?03 鈫?04 鈫?05 鈫?06 鈫?07 鈫?08 鈫?08b 鈫?09 鈫?10 | `/dev-flow:standard` |
| **full** | L锛?6+ 鏂囦欢 / 3+ 妯″潡 | 01 鈫?02 鈫?03 鈫?04 鈫?05 鈫?06 鈫?07 鈫?08 鈫?08b 鈫?09 鈫?10 | `/dev-flow:full` |

涓嶇‘瀹氭椂鍊惧悜 standard锛涙柊鎵嬮娆′娇鐢ㄥ缓璁?standard 鎴?full銆俼uick 涓嶆槸鈥滆烦杩囨祦绋嬧€濓紝鑰屾槸杞婚噺娴佺▼锛氫粛鍒涘缓 design/plan/worktree/flow-state锛屼絾璺宠繃璁捐涓撳璇勫銆佹祴璇曟枃妗ｃ€丒2E銆乵erge-verify銆?

## 闃舵閫熸煡

| # | 鍛戒护 | 鍋氫粈涔?| 鐙珛鍙敤 |
|---|------|--------|---------|
| 01 | `/dev-flow:design` | 浜や簰寮忛渶姹傛⒊鐞?鈫?13 绔犺璁℃枃妗?| 鏂颁换鍔¤捣鐐?|
| 02 | `/dev-flow:review` | 4 涓撳骞惰璇勫璁捐鏂囨。 | 闇€ 01 |
| 03 | `/dev-flow:test-doc` | 璁捐鏂囨。 鈫?娴嬭瘯鐢ㄤ緥 + 骞傜瓑鏁版嵁 SQL | 闇€ 02 |
| 04 | `/dev-flow:plan` | 闃插够瑙夋牳瀹?+ 浠诲姟绾у疄鏂借鍒?| 闇€ 03 |
| 05 | `/dev-flow:worktree` | 闅旂 git worktree + 鐜鍒濆鍖?| 闇€ 04 |
| 06 | `/dev-flow:implement` | 鎸夎鍒掓墽琛屼唬鐮佷慨鏀癸紝妯″潡绾х紪璇戦獙璇?| 闇€ 05 |
| 07 | `/dev-flow:code-review` | 4 涓撳骞惰瀹?git diff锛孋ritical 鑷姩淇 | **浠绘剰闃舵瑙﹀彂** |
| 08 | `/dev-flow:e2e` | 娴嬭瘯鏂囨。 鈫?Playwright 鈫?鎵ц 鈫?鎶ュ憡 | 闇€ 07 |
| 08b | `/dev-flow:verify` | 涓氬姟闂幆楠岃瘉锛堝璁?鍔ㄧ嚎/瀵归綈/鏁版嵁锛?| 闇€ 08 |
| 09 | `/dev-flow:merge-verify` | 鍚堝苟鍥炰富宸ヤ綔鍖?+ 1 杞?review/E2E | 闇€ 08b |
| 10 | `/dev-flow:commit` | 鍘熷瓙鎻愪氦鎷嗗垎锛堜笉 push锛墊 闇€ 09 |
| 11 | `/dev-flow:update` | 妫€鏌?+ 瀹夎 dev-flow 鏇存柊 | 鐙珛 |
| 12 | `/dev-flow:submit-learnings` | learning 鏁版嵁鎻愪氦 PR | Phase 10 鍚庡彲閫?|

## 鍐呯疆鑳藉姏搴?

dev-flow v2.0 鑷寘鍚紝涓嶄緷璧栧閮?superpowers 鎻掍欢銆傛墍鏈夎兘鍔涘唴宓屼簬瀛?skill 涓細

| Verifiers锛堜富鍔ㄩ獙璇侊級| `verifiers/` | build / quality-gate / schema-preflight |
| Patterns锛堟寜 stack 鍚敤锛墊 `patterns/` | orm/mybatis 路 frontend/vue2-element 路 backend/ruoyi-error 路 language/jdk8-compat 路 workflow/{fullstack-module,coding-standards} |
| Helpers锛堝伐鍏凤級| `helpers/` | module-nav 路 db-query 路 e2e-playwright-patterns |
| E2E 娴嬭瘯 | `skills/dev-flow-e2e/` | Playwright 鍏ㄦ祦绋?+ 妯℃澘 |

鎸?`{{config.stack.*}}` + `{{config.patterns_enabled}}` 鍚敤瀵瑰簲鍐呭銆?

## 鎵ц娴佺▼

1. **鍔犺浇椤圭洰閰嶇疆** 鈥?`Read .dev-flow/config.md` 鈫?缂撳瓨 config锛堣涓婃柟锛?
2. **瑙ｆ瀽鍙傛暟** 鈥?鎻愬彇闃舵鍚嶏紙绗竴涓啋鍙峰悗鐨勮瘝锛夊拰鍓╀綑鍙傛暟
3. **鏃犲弬妫€娴?* 鈥?娌℃湁闃舵鍚?鈫?鎵ц銆屾棤鍙傝皟鐢ㄨ涓恒€?
4. **鏌ユ壘/鍒涘缓 flow-state**锛?
   - 鎵弿 `{{config.paths.plan_dir}}*-flow-state.md`
   - 鎵惧埌鏈畬鎴?鈫?缁х画锛沝esign 闃舵涓旀棤娲昏穬 鈫?鍒涘缓鏂帮紱鍏朵粬闃舵涓旀壘涓嶅埌 鈫?鎻愮ず鍏?`/dev-flow:design`
5. **鍓嶇疆妫€鏌?* 鈥?楠岃瘉鍓嶇疆闃舵 = `completed`锛坈ode-review 闄ゅ锛?
6. **璋冪敤瀛?skill** 鈥?Skill("dev-flow:{phase}") 鎴?Read 瀵瑰簲 skill 鏂囦欢
7. **瀛?skill 鎵ц** 鈥?涓ユ牸鎸?phase 鏂囦欢姝ラ
8. **鏇存柊 flow-state** 鈥?瀹屾垚鏃惰皟鐢?`phases/_common.md 搂update-flow-state`
9. **鎻愮ず涓嬩竴姝?* 鈥?杈撳嚭鏈樁娈靛畬鎴?+ 涓嬩竴姝ュ缓璁懡浠わ紙鏍规嵁褰撳墠 preset锛?

## 棰勮宸紓鐭╅樀

standard 鍜?full 璧扮浉鍚岀殑闃舵閾撅紝浣?**gate 涓ユ牸搴︿笉鍚?*銆傚悇瀛?skill 閫氳繃璇诲彇 flow-state 涓殑 `preset` 瀛楁鍐冲畾琛屼负锛?

| 缁村害 | quick | standard | full |
|------|-------|----------|------|
| 璁捐璇勫 | 璺宠繃 | 1 杞?4 涓撳骞惰 | 2 杞細绗?1 杞?4 涓撳 鈫?淇 鈫?绗?2 杞氦鍙夐獙璇?|
| 浠ｇ爜瀹℃煡 | 1 瑙嗚绮剧畝 | 1 杞?4 涓撳 | 1 杞?4 涓撳 + Critical 鑷姩淇鍚庡啀 1 杞娊鏌?|
| E2E 闂ㄧ | 璺宠繃 | P0 100% + P1 100% | P0 100% + P1 100% + P2 鈮?80% |
| merge-verify 瀹℃煡 | 璺宠繃 | 1 杞?| 2 杞紙鍚?code-review 妯″紡锛墊
| Phase 08b (verify) | 璺宠繃 | 鍙€夛紙闈?gate锛?| 蹇呴€夛紙gate锛?|
| Iron Law | 鏃?| 鏃?| Phase 01 纭鍚庢棤浜哄€煎畧锛?2-10 涓嶆殏鍋?|

瀛?skill 璇诲彇 preset 鐨勬柟寮忥細`Read flow-state 鈫?鎻愬彇 preset 瀛楁 鈫?鎸?preset 閫夋嫨瀵瑰簲琛屼负鍒嗘敮`銆?

## 棰勮缂栨帓锛圥reset Orchestration锛?

褰撶敤鎴疯Е鍙?`/dev-flow:quick`銆乣/dev-flow:standard` 鎴?`/dev-flow:full` 鏃讹紝**鑷姩鎸夊簭鎵ц鏁存潯閾?*锛?

```
quick:    01 鈫?04 鈫?05 鈫?06 鈫?07 鈫?10
standard: 01 鈫?02 鈫?03 鈫?04 鈫?05 鈫?06 鈫?07 鈫?08 鈫?08b 鈫?09 鈫?10
full:     01 鈫?02 鈫?03 鈫?04 鈫?05 鈫?06 鈫?07 鈫?08 鈫?08b 鈫?09 鈫?10
```

### full 棰勮寮哄埗鎬ц鍒欙紙Iron Law锛?

`/dev-flow:full` 鍚姩鏃讹紝蹇呴』鍚戠敤鎴峰睍绀轰互涓嬭鍒欏苟鑾峰緱鏄庣‘鍚屾剰鍚庢墠鑳藉紑濮嬫墽琛岋細

```
鈿狅笍  Full 妯″紡寮哄埗鎬ц鍒欙細

1. Phase 01 (design) 鏄敮涓€涓庢偍浜や簰纭鐨勯樁娈?
   - 鎵€鏈夐渶姹傞棶棰樺皢鍦?design 闃舵閫愪竴涓庢偍纭
   - 鎮ㄧ殑闇€姹傜‘璁ゆ槸鍚庣画鎵€鏈夐樁娈电殑鍞竴渚濇嵁

2. design 鏂囨。缁忔偍纭杈撳嚭鍚庯紝杩涘叆鏃犱汉鍊煎畧鎵ц妯″紡
   - Phase 02 ~ 10 灏嗚嚜鍔ㄦ寜搴忔墽琛岋紝涓嶅啀鏆傚仠绛夊緟鎮ㄧ殑纭
   - 姣忎釜闃舵瀹屾垚鍚庤緭鍑鸿繘搴︼細鉁?Phase NN: {name} 瀹屾垚 鈫?鑷姩杩涘叆 Phase NN: {next_name}
   - 浠呭湪闃舵澶辫触锛圔LOCKED锛夋椂鏆傚仠绛夊緟鎮ㄧ殑鎸囩ず

3. 鎵€鏈夐樁娈靛繀椤讳弗鏍兼寜搴忔墽琛岋紝涓嶅緱璺宠繃浠讳綍闃舵
   - 璺宠繃 = 杩濆弽 Iron Law锛岀瓑鍚屼簬鏈獙璇佸氨澹扮О瀹屾垚

纭寮€濮嬶紵(杈撳叆 "纭" 鎴栨弿杩版偍鐨勯渶姹?
```

**full 棰勮浜や簰妯″紡鍒囨崲**锛?

| 闃舵 | 妯″紡 | 琛屼负 |
|------|------|------|
| Phase 01 design | **浜や簰妯″紡** | 閫愪竴鎻愰棶锛岀瓑寰呯敤鎴峰洖绛旓紱鏂规瀵规瘮锛岀瓑寰呯敤鎴烽€夋嫨锛涜璁℃枃妗ｈ緭鍑猴紝绛夊緟鐢ㄦ埛瀹℃壒 |
| Phase 02 ~ 10 | **鏃犱汉鍊煎畧妯″紡** | 鑷姩鎸夊簭鎵ц锛屼粎杈撳嚭杩涘害鍜岀粨鏋滐紱澶辫触鏃舵殏鍋滐紱鎴愬姛鏃惰嚜鍔ㄨ繘鍏ヤ笅涓€闃舵 |

**鏃犱汉鍊煎畧妯″紡涓嬬殑鍞竴渚嬪**锛堝厑璁告殏鍋滐級锛?
- 闃舵鎵ц澶辫触涓旀棤娉曡嚜鍔ㄦ仮澶嶏紙BLOCKED锛?
- 闇€瑕佺敤鎴锋彁渚涘閮ㄤ俊鎭紙鏁版嵁搴撳瘑鐮併€丄PI Key 绛夛級
- 闇€瑕佺敤鎴锋墜鍔ㄨВ鍐?git 鍐茬獊

### 缂栨帓瑙勫垯

1. 鍦?flow-state 涓褰曞綋鍓?preset锛坄preset: quick` / `standard` / `full`锛?
2. 姣忎釜闃舵瀹屾垚鍚庯紝璇诲彇 flow-state 涓殑 preset锛岀‘瀹氫笅涓€涓樁娈?
3. **鑷姩璋冪敤涓嬩竴涓瓙 skill**锛堜笉绛夌敤鎴锋墜鍔ㄨ緭鍏ヤ笅涓€涓懡浠わ級
4. 閬囧埌 BLOCKED / 鐢ㄦ埛鎷掔粷 鈫?鏆傚仠缂栨帓锛岃緭鍑哄綋鍓嶇姸鎬?
5. 姣忎釜闃舵瀹屾垚鏃惰緭鍑猴細`鉁?Phase NN: {name} 瀹屾垚 鈫?鑷姩杩涘叆 Phase NN: {next_name}`

### preset 鎰熺煡鐨勪笅涓€姝ユ槧灏?

| 褰撳墠闃舵瀹屾垚 | quick 涓嬩竴姝?| standard/full 涓嬩竴姝?|
|-------------|-------------|---------------------|
| 01 design | 04 plan | 02 review |
| 02 review | 鈥?| 03 test-doc |
| 03 test-doc | 鈥?| 04 plan |
| 04 plan | 05 worktree | 05 worktree |
| 05 worktree | 06 implement | 06 implement |
| 06 implement | 07 code-review | 07 code-review |
| 07 code-review | **10 commit** | 08 e2e |
| 08 e2e | 鈥?| 08b verify |
| 08b verify | 鈥?| 09 merge-verify |
| 09 merge-verify | 鈥?| 10 commit |
| 10 commit | 馃帀 瀹屾垚 | 馃帀 瀹屾垚 |

**鏃?preset 棰勮鐨勫崟闃舵璋冪敤**锛堝 `/dev-flow:design`锛夛細
- 鎵ц鍗曚釜闃舵
- 瀹屾垚鍚庢牴鎹?flow-state 涓殑 preset锛堝鏈夛級寤鸿涓嬩竴姝?
- 鏃?preset 鈫?寤鸿瀹屾暣鐨?standard 閾句笅涓€姝?
## 鏃犲弬璋冪敤琛屼负

鐢ㄦ埛杈撳叆 `/dev-flow` 涓嶅甫闃舵鍙傛暟鏃讹細

1. **鎵弿娲昏穬 flow-state**锛歚Glob {{config.paths.plan_dir}}*-flow-state.md`
2. 鏈夋椿璺?flow-state 鈫?**楠岃瘉瀹屾暣鎬?*锛堣涓嬫柟 flow-state 瀹归敊锛夆啋 杈撳嚭杩涘害姒傝锛堝凡瀹屾垚 / 杩涜涓?/ 寰呭姙 phase锛?
3. 鏃犳椿璺?鈫?杈撳嚭鍙敤鎿嶄綔娓呭崟
4. **璇㈤棶鐢ㄦ埛鎰忓浘**

## flow-state 瀹归敊

璇诲彇 flow-state 鏃舵墽琛屽畬鏁存€ф牎楠岋細

1. **鏂囦欢闈炵┖** 鈥?绌烘枃浠?鈫?鎻愮ず "flow-state 鎹熷潖锛屽缓璁垹闄ゅ悗閲嶆柊 `/dev-flow:design`"
2. **鍖呭惈 Phase 鐘舵€?* 鈥?鑷冲皯鏈変竴涓?`### Phase NN` 娈佃惤 鈫?鏃犲垯瑙嗕负鎹熷潖
3. **Preset 鍙瘑鍒?* 鈥?`preset:` 瀛楁涓?`quick` / `standard` / `full` 涔嬩竴 鈫?缂哄け鍒欓粯璁?`standard`
4. **鎹熷潖鎭㈠** 鈥?鎻愮ず鐢ㄦ埛閫夋嫨锛歚1) 鍒犻櫎骞堕噸鏂板紑濮?2) 鎵嬪姩淇 flow-state`

## flow-state 鏂囦欢鍛藉悕

鏍煎紡锛歚{{config.paths.plan_dir}}YYYYMMDD_NN_xxx-flow-state.md`
- `YYYYMMDD`锛氬垱寤烘棩鏈?
- `NN`锛氬綋鏃ュ簭鍙?
- `xxx`锛氬姛鑳界畝绉?

## 鐗规畩瑙勫垯

- `/dev-flow:code-review` 浠绘剰闃舵瑙﹀彂锛屼笉瑕佹眰鍓嶇疆
- `/dev-flow:design` 鎬绘槸鍒涘缓鏂?flow-state锛堟柊浠诲姟锛?
- 闃舵渚濊禆涓嶆弧瓒?鈫?鎻愮ず鍏堝仛缂哄け闃舵
- quick/standard 棰勮锛氱敤鎴峰潥鎸佽烦杩?鈫?鏍囪 skipped 鍚庣户缁?
- full 棰勮锛氫笉寰楄烦杩囦换浣曢樁娈碉紙Iron Law锛夛紝璺宠繃 = 缁堟娴佺▼

## 璇︾粏瑙勫垯绱㈠紩锛堟寜闇€ Read锛?

| 涓婚 | 璺緞 |
|------|------|
| 鏃犱汉鍊煎畧妯″紡 / 璐ㄩ噺闂ㄦ帶 / 閿欒澶勭悊 | `references/auto-mode.md` |
| 瀛︿範鏁版嵁 / 搴﹂噺 / PR 鎻愪氦娴佺▼ | `references/learning-pipeline.md` |
| Phase 鍏变韩姝ラ锛坙oad-learning / capture / update-state / Gate锛?| `phases/_common.md` |
| 閰嶇疆鏂囦欢瀹屾暣 schema | `.dev-flow.config.example.md` |

## 鐗堟湰

褰撳墠锛?.1.0锛?026-05-26 娌荤悊瑙勫垯娉涘寲 + pre-commit hook锛?
- v1.0.0 鈫?v1.1.0锛歱hase 鑷寘鍚寲锛堣В澶栭儴 skill 璋冪敤锛?
- v1.1.0 鈫?v1.2.0锛氶€氱敤鎻掍欢鍖栵紙71 澶勭‖缂栫爜 鈫?鍗犱綅绗︼紱13 涓?L1 skill 澶嶅埢锛?
- v1.2.0 鈫?v2.0.0锛氬骞冲彴鎻掍欢 + 瀛?skill 鎷嗗垎 + superpowers 鏂规硶璁哄唴宓?+ 鑷寘鍚?
- v2.0.0 鈫?v2.0.1锛?3 涓瓙 skill 瀹屾暣鍖?+ superpowers 10 鏂规硶璁烘暣鍚?+ Full Iron Law
- v2.0.1 鈫?v2.0.2锛欵2E 鏂规硶璁哄悎骞?+ Phase 瑙ｈ€?+ 5 妯℃澘鍗囩骇 + checkpoint tag
- v2.0.2 鈫?v2.1.0锛氭不鐞嗚鍒欐硾鍖栵紙瀹屾垚璇佹嵁+婢勬竻闃堝€?閲嶆瀯绾緥+Feedback鐢熷懡鍛ㄦ湡+浜х墿璺緞+鏂囨。鐘舵€佹満锛? pre-commit hook

瀹夎璺緞锛堝悇骞冲彴锛夛細
- Claude Code: `.claude/skills/dev-flow/`
- Codex: `.codex/skills/dev-flow/`
- Gemini CLI: gemini-extension.json 娉ㄥ唽
- Copilot CLI / Cursor: 鎻掍欢娉ㄥ唽
