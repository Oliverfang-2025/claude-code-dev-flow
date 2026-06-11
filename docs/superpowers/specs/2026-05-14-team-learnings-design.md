# Team-Learnings 浠撳簱鏋舵瀯璁捐

> 鏃ユ湡锛?026-05-14
> 鐘舵€侊細鏂规璁捐瀹屾垚锛屽緟璁ㄨ缁嗚妭鍚庡疄鏂?> 鍏宠仈锛氬熀浜?dev-flow v2.0 鐨勮法椤圭洰缁忛獙鍏变韩闇€姹?
## 1. 鐩爣

瑙ｅ喅鍥㈤槦澶氫汉浣跨敤 dev-flow 鏃讹紝缁忛獙娌夋穩鍒嗘暎鍦ㄥ悇椤圭洰鏈湴鐨勯棶棰樸€傞€氳繃鐙珛 Git 浠撳簱闆嗕腑绠＄悊鍥㈤槦缁忛獙锛屽疄鐜帮細

- 璺ㄩ」鐩粡楠屽鐢紙閫氱敤缁忛獙 + 鎶€鏈爤缁忛獙锛?- 澶氫汉鍗忎綔璐＄尞鏃犲啿绐?- 涓?dev-flow 鏃犵紳闆嗘垚

## 2. 鏍稿績妯″瀷

### 鍙屾簮鍔犺浇

dev-flow 鍔犺浇缁忛獙鏃堕伒寰弻婧愪紭鍏堢骇锛?
1. **椤圭洰鏈湴** `.dev-flow/learnings.md`锛堜紭鍏堬級鈥?椤圭洰鐗规湁鐨勭粡楠?2. **team-learnings 鎻掍欢**锛堣ˉ鍏咃級鈥?鍥㈤槦鍏变韩鐨勯€氱敤/鎶€鏈爤/涓氬姟鍩熺粡楠?
涓ゆ簮鍚堝苟鏃讹紝椤圭洰鏈湴浼樺厛绾ф洿楂橈紱鍐茬獊涓嶈鐩栵紝浠ラ」鐩湰鍦颁负鍑嗐€?
### Append-Only 鍗忎綔

- 璐＄尞鑰呴€氳繃鍒嗘敮鎻?PR 杩藉姞鏂扮粡楠岋紝涓嶇洿鎺ョ紪杈戝凡鏈夋潯鐩?- CI 闂ㄦ帶鍚堝苟锛氳娉曟牎楠?+ 鍘婚噸妫€娴?+ 鏁忔劅鏁版嵁鎵弿
- 鍚堝苟鍚庣敱缁存姢鑰呮暣鐞嗗綊绫?
### 涓夌骇鍒嗙被

鍩轰簬瀵?MES 椤圭洰 83 鏉＄粡楠岀殑缁熻鍒嗘瀽锛?
| 鍒嗙被 | 鍗犳瘮 | 鍐呭 | 鍔犺浇鏉′欢 |
|------|------|------|----------|
| **universal**锛堥€氱敤锛?| 36% | Git 鎶€宸с€佽皟璇曟ā寮忋€佽璁℃ā寮忋€佸懡鍚嶈鑼?| 濮嬬粓鍔犺浇 |
| **stack**锛堟妧鏈爤锛?| 40% | Spring Boot銆丮yBatis銆乂ue2銆丳ostgreSQL 绛?| 鍖归厤 `.dev-flow/config.md` 鐨?`stack.*` |
| **domain**锛堜笟鍔″煙锛?| 24% | MES 鍗婂浣撱€侀厤鏂圭鐞嗐€丆IM 娴佺▼绛?| 鍖归厤 `.dev-flow/config.md` 鐨?`project.domain`锛堟柊澧炲瓧娈碉級 |

鍔犺浇鏃朵粎璇诲彇鍖归厤褰撳墠椤圭洰閰嶇疆鐨勬枃浠讹紝鍑忓皯鏃犲叧 token 娑堣€椼€傚疄娴嬩及绠楋細300-800 tokens/phase锛堝叏閲忕害 4500 tokens锛夈€?
## 3. 浠撳簱缁撴瀯

```
claude-team-learnings/
鈹溾攢鈹€ .claude-plugin/
鈹?  鈹溾攢鈹€ marketplace.json              鈫?Claude Code 鎻掍欢甯傚満娉ㄥ唽
鈹?  鈹斺攢鈹€ plugin.json                   鈫?鎻掍欢鍏冩暟鎹?鈹溾攢鈹€ skills/
鈹?  鈹斺攢鈹€ using-team-learnings/
鈹?      鈹斺攢鈹€ SKILL.md                  鈫?鍏ュ彛 skill锛堝钩鍙版娴?+ 鍔犺浇閫昏緫锛?鈹溾攢鈹€ learnings/
鈹?  鈹溾攢鈹€ universal.md                  鈫?閫氱敤缁忛獙
鈹?  鈹溾攢鈹€ stacks/
鈹?  鈹?  鈹溾攢鈹€ spring-boot-mybatis.md    鈫?Spring Boot + MyBatis 鏍?鈹?  鈹?  鈹溾攢鈹€ express-prisma.md         鈫?Express + Prisma 鏍?鈹?  鈹?  鈹斺攢鈹€ django-postgresql.md      鈫?Django + PostgreSQL 鏍?鈹?  鈹斺攢鈹€ domains/
鈹?      鈹溾攢鈹€ mes-semiconductor.md      鈫?MES 鍗婂浣撳埗閫?鈹?      鈹斺攢鈹€ ecommerce.md              鈫?鐢靛晢涓氬姟
鈹溾攢鈹€ templates/
鈹?  鈹斺攢鈹€ PR-template.md                鈫?缁忛獙璐＄尞 PR 妯℃澘
鈹溾攢鈹€ CLAUDE.md                         鈫?Claude Code 鍏ュ彛
鈹溾攢鈹€ GEMINI.md                         鈫?Gemini CLI 鍏ュ彛
鈹溾攢鈹€ AGENTS.md                         鈫?Codex 鍏ュ彛
鈹斺攢鈹€ .github/
    鈹斺攢鈹€ workflows/
        鈹斺攢鈹€ validate.yml              鈫?CI锛氳娉曟牎楠?+ 鍘婚噸 + 鏁忔劅鏁版嵁鎵弿
```

### marketplace.json 绀轰緥

```json
{
  "name": "team-learnings-marketplace",
  "description": "Team Learnings 鈥?璺ㄩ」鐩粡楠屽叡浜彃浠?,
  "owner": {
    "name": "your-team",
    "url": "https://gitee.com/your-team"
  },
  "plugins": [
    {
      "name": "team-learnings",
      "description": "Cross-project experience sharing for dev-flow teams",
      "source": "./",
      "author": {
        "name": "your-team",
        "url": "https://gitee.com/your-team"
      }
    }
  ]
}
```

### learnings 鏂囦欢鏍煎紡

姣忔潯缁忛獙閬靛惊缁熶竴鏍煎紡锛?
```markdown
## LEARN-{YYYYMMDD}-{NNN}: {鏍囬}

- **鍒嗙被**: universal | stack:xxx | domain:xxx
- **鏉ユ簮椤圭洰**: {椤圭洰鍚峿
- **瑙﹀彂鍦烘櫙**: {浠€涔堟儏鍐典笅閫傜敤}
- **缁忛獙鍐呭**: {鍏蜂綋缁忛獙}
- **鍙嶆ā寮?*: {瑕侀伩鍏嶇殑鍋氭硶}锛堝彲閫夛級

---
```

绀轰緥锛?
```markdown
## LEARN-20260508-001: MyBatis 鍔ㄦ€?SQL 鐨?OGNL 绌哄瓧绗︿覆闄烽槺

- **鍒嗙被**: stack:spring-boot-mybatis
- **鏉ユ簮椤圭洰**: ktg-mes
- **瑙﹀彂鍦烘櫙**: MyBatis XML 涓娇鐢?`<if test="field != null">` 鍒ゆ柇瀛楃涓插瓧娈?- **缁忛獙鍐呭**: 褰?`field = ""` 鏃讹紝OGNL 琛ㄨ揪寮?`field != null` 涓?true 浣嗕笟鍔′笂鍙兘闇€瑕佽涓虹┖銆傛帹鑽愪娇鐢?`<if test="field != null and field != ''">` 鍙岄噸鍒ゆ柇
- **鍙嶆ā寮?*: 浠呯敤 `field != null` 鍒ゆ柇瀛楃涓诧紝瀵艰嚧绌哄瓧绗︿覆缁曡繃鏉′欢鍒嗘敮

---
```

## 4. 鍘婚噸绛栫暐

### 鍐欏叆鏃跺幓閲嶏紙Phase 10 鎻愬彇鏃讹級

1. 瑙ｆ瀽鏂扮粡楠岀殑鍏抽敭璇嶉泦鍚?2. 涓?team-learnings 浠撳簱涓悓鍒嗙被鐨勫凡鏈夋潯鐩绠?Jaccard 鐩镐技搴?3. 鐩镐技搴?鈮?0.85 瑙嗕负閲嶅锛岃烦杩囨垨鍚堝苟

```
Jaccard(A, B) = |A 鈭?B| / |A 鈭?B|
闃堝€? 0.85锛堢粡楠岃瘉鍦?MES 鏁版嵁闆嗕笂璇垽鐜?< 5%锛?```

### CI 鍚堝苟鏃跺幓閲?
PR 鎻愪氦鍚庯紝CI 娴佹按绾胯嚜鍔細

1. 鎻愬彇 PR 涓柊澧炴潯鐩殑鍏抽敭璇?2. 涓庝富鍒嗘敮宸叉湁鏉＄洰姣斿
3. 鐩镐技搴?鈮?0.85 鐨勬潯鐩爣璁颁负 `鈿狅笍 potential-duplicate`
4. 缁存姢鑰呭喅瀹氬悎骞躲€佸幓閲嶆垨鎷掔粷

## 5. 涓?dev-flow 闆嗘垚

### 5.1 鍙屾簮 搂load-learning

淇敼 `phases/_common.md` 鐨?`搂load-learning` 涓哄弻婧愭ā寮忥細

```markdown
搂load-learning锛堝弻婧愭ā寮忥級

1. 璇诲彇椤圭洰鏈湴 `.dev-flow/learnings.md`锛堜紭鍏堬級
2. 妫€娴?team-learnings 鎻掍欢鏄惁宸插畨瑁咃紙Skill "team-learnings" 鍙敤锛?3. 鑻ュ凡瀹夎锛屽姞杞藉尮閰嶅綋鍓?stack/domain 鐨勭粡楠岋紙琛ュ厖锛屼笉瑕嗙洊鏈湴锛?4. 鍚堝苟鍘婚噸锛氭湰鍦板凡鏈夊垯璺宠繃鎻掍欢涓浉鍚屾潯鐩?```

### 5.2 鏂板瀛?skill锛歞ev-flow:merge-learnings

```
/dev-flow:merge-learnings [mode]

mode:
  - interactive锛堥粯璁わ級: 灞曠ず寰呭悎骞剁粡楠岋紝閫愪竴纭
  - dry-run: 浠呰緭鍑洪瑙堬紝涓嶅疄闄呮墽琛?  - ci: CI 鐜浣跨敤锛岃嚜鍔ㄥ幓閲?+ 鎻愪氦
```

鎵ц娴佺▼锛?
1. 璇诲彇椤圭洰鏈湴 `.dev-flow/learnings.md` 涓湭鍚屾鐨勬潯鐩?2. 鎸?universal / stack / domain 鍒嗙被
3. 涓?team-learnings 浠撳簱姣斿鍘婚噸
4. 鍒涘缓鍒嗘敮 `learning/{YYYYMMDD}-{author}-{flow-id}`
5. 杩藉姞鍒板搴斿垎绫绘枃浠?6. 鎻愪氦 PR

### 5.3 Phase 10 submit-learnings 澧炲己

鐜版湁 Phase 10 鐨?submit-learnings 姝ラ澧炲姞涓€涓€夐」锛?
```
鎻愪氦缁忛獙鍒帮細
  [1] 椤圭洰鏈湴 .dev-flow/learnings.md锛堥粯璁わ紝浠呭奖鍝嶆湰椤圭洰锛?  [2] team-learnings 浠撳簱锛堣法椤圭洰鍏变韩锛岄渶 team-learnings 鎻掍欢宸插畨瑁咃級
  [3] 涓よ€呴兘鎻愪氦
```

閫夋嫨 2 鎴?3 鏃讹紝鑷姩鎵ц merge-learnings 閫昏緫銆?
## 6. 璐＄尞璺緞

### 璺緞 1锛氳嚜鍔ㄦ彁鍙栵紙Phase 10锛?
閫氳繃 dev-flow 姝ｅ父娴佺▼鐨?Phase 10 鑷姩瑙﹀彂銆傚紑鍙戣€呮棤闇€鎵嬪姩鎿嶄綔銆?
### 璺緞 2锛氬崐鑷姩锛?dev-flow:merge-learnings锛?
鍦ㄤ换浣曟椂鍊欐墜鍔ㄨЕ鍙戯紝浜や簰寮忛€夋嫨瑕佽础鐚殑缁忛獙鏉＄洰銆?
### 璺緞 3锛氭墜鍔?PR

鐩存帴缂栬緫 team-learnings 浠撳簱鐨?learnings 鏂囦欢锛屾彁 PR銆傞€傚悎闈?dev-flow 椤圭洰涔熻础鐚粡楠岀殑鍦烘櫙銆?
## 7. CI 娴佹按绾?
### validate.yml

```yaml
name: Validate Learnings
on:
  pull_request:
    paths:
      - 'learnings/**'

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Syntax Check
        run: |
          # 楠岃瘉姣忔潯缁忛獙鍖呭惈蹇呴渶瀛楁
          # 鍒嗙被銆佹潵婧愰」鐩€佽Е鍙戝満鏅€佺粡楠屽唴瀹?
      - name: Dedup Check
        run: |
          # 鎻愬彇 PR 鏂板鏉＄洰鍏抽敭璇?          # 涓庝富鍒嗘敮宸叉湁鏉＄洰璁＄畻 Jaccard 鐩镐技搴?          # 鏍囪 鈮?0.85 鐨勬潯鐩?
      - name: Sensitive Data Scan
        run: |
          # 妫€娴?IP銆佸瘑鐮併€乀oken銆佸唴閮?URL 绛?          # 鍙戠幇鍒欓樆姝㈠悎骞?```

## 8. 鐗堟湰绠＄悊

- 鏃ュ巻鐗堟湰鍙凤細`v{YYYY}.{MM}.{N}`锛堝 `v2026.05.1`锛?- 姣忔湀鐢辩淮鎶よ€呮眹鎬诲綋鏈堝悎骞剁殑缁忛獙锛屾墦鐗堟湰鏍囩
- 鍒嗘敮绛栫暐锛歚learning/{YYYYMMDD}-{author}-{flow-id}`

## 9. 瀹夎浣跨敤

### 瀹夎

```
# 鍦?Claude Code 涓?/plugin add-marketplace git https://gitee.com/your-team/claude-team-learnings.git
/plugin install team-learnings@team-learnings-marketplace
```

### 浣跨敤

瀹夎鍚庤嚜鍔ㄧ敓鏁堛€俤ev-flow 鍚?phase 鐨?`搂load-learning` 浼氳嚜鍔ㄥ姞杞藉尮閰嶇殑缁忛獙銆?
### 璐＄尞

```
/dev-flow:merge-learnings           # 浜や簰寮忚础鐚?/dev-flow:merge-learnings dry-run   # 棰勮妯″紡
```

## 10. MES 椤圭洰缁忛獙杩佺Щ

灏?MES 椤圭洰 `.dev-flow/learnings.md` 涓殑 83 鏉＄粡楠屾寜涓夌骇鍒嗙被杩佺Щ锛?
| 鍒嗙被 | 鏉＄洰鏁?| 鐩爣鏂囦欢 |
|------|--------|----------|
| universal | 30 | `learnings/universal.md` |
| stack: spring-boot-mybatis | 33 | `learnings/stacks/spring-boot-mybatis.md` |
| domain: mes-semiconductor | 20 | `learnings/domains/mes-semiconductor.md` |

杩佺Щ鏃朵繚鎸佸師濮?`LEARN-` ID 涓嶅彉锛岃拷鍔犳潵婧愰」鐩爣璁般€?
## 11. 寰呰璁轰簨椤?
- [ ] 浠撳簱鎵樼骞冲彴锛圙itee / GitHub / 绉佹湁 GitLab锛?- [ ] CI 娴佹按绾跨殑鏁忔劅鏁版嵁鎵弿瑙勫垯缁嗗寲
- [ ] Jaccard 鐩镐技搴﹂槇鍊兼槸鍚﹂渶瑕佹寜鍒嗙被璋冧紭
- [ ] 缁存姢鑰呮潈闄愭ā鍨嬶紙璋佽礋璐ｅ悎骞?PR锛?- [ ] `.dev-flow/config.md` 鏄惁闇€瑕佹柊澧?`project.domain` 瀛楁
- [ ] 鏄惁闇€瑕?team-learnings 鐨?Web 鐣岄潰鎴栨悳绱㈠姛鑳?- [ ] 缁忛獙鏉＄洰鐨勭敓鍛藉懆鏈熺鐞嗭紙杩囨椂缁忛獙鐨勫綊妗?鍒犻櫎鏈哄埗锛?
## 12. 瀹炴柦璺嚎鍥撅紙鑽夋锛?
### 闃舵 1锛氫粨搴撴惌寤?
- 鍒涘缓 `claude-team-learnings` 浠撳簱
- 缂栧啓 marketplace.json / plugin.json / CLAUDE.md
- 杩佺Щ MES 椤圭洰 83 鏉＄粡楠屽埌涓夌骇鍒嗙被

### 闃舵 2锛歞ev-flow 闆嗘垚

- 淇敼 `phases/_common.md` 鐨?`搂load-learning` 涓哄弻婧愭ā寮?- 鏂板 `skills/dev-flow-merge-learnings/SKILL.md`
- 澧炲己 Phase 10 submit-learnings 閫夐」

### 闃舵 3锛欳I 鑷姩鍖?
- 缂栧啓 `.github/workflows/validate.yml`
- 瀹炵幇璇硶鏍￠獙 + 鍘婚噸妫€娴?+ 鏁忔劅鏁版嵁鎵弿
- 娴嬭瘯绔埌绔础鐚祦绋?
### 闃舵 4锛氫紭鍖?
- Token 娑堣€楃洃鎺у拰浼樺寲
- 缁忛獙鏉＄洰璐ㄩ噺璇勫垎
- 杩囨椂缁忛獙褰掓。鏈哄埗
