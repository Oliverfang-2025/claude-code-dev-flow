# CHANGELOG

## [2.1.1] - 2026-06-11

### 技能目录 kebab-case 归一化 + 全量审计修复

#### 变更
- 13 个子 skill 目录从 Unicode U+F03A 变更为 kebab-case (dev-flow-design, 等)
- 更新所有路径引用 15 个文件
- 保留 skill 逻辑名 (name: dev-flow:design) 和 CLI 触发 (/dev-flow:design) 不变

#### 修复
- .gitignore 补全 8 条忽略规则
- plan-template.md 扩展为 14 个精确 Task
- 去重: submit-learnings 学习规则引用 learning-pipeline.md
- 去重: verify 借口表引用 _common.md §gate-verification
- fullstack-module.md 标题修正: 9 文件 → 11 文件
- review-architect.md 去 MES 硬编码
- verifiers/build.md 修复死引用
- ruoyi-error.md 补充 MySQL 对应码

---

## [2.1.0] - 2026-05-26

### 娌荤悊瑙勫垯娉涘寲锛圡ES 椤圭洰瀹炴垬缁忛獙 鈫?閫氱敤瑙勫垯锛?

#### 鏂板
- `phases/_common.md` 鏂板 搂completion-evidence锛堝畬鎴愯瘉鎹笁鍒楁硶锛夆€?鍏ㄥ眬鍔犺浇
- `phases/_common.md` 鏂板 搂clarification-threshold锛堟緞娓呴槇鍊硷級鈥?鍏ㄥ眬鍔犺浇
- `references/governance/refactor-discipline.md`锛堥噸鏋勭邯寰嬶細涓嶇暀鍏滃簳榛樿鍊硷級
- `references/governance/feedback-lifecycle.md`锛團eedback 鈫?Rules 鍗囩骇璺緞涓庡綊妗ｏ級
- `references/governance/output-paths.md`锛堜骇鐗╄緭鍑鸿矾寰勮鑼冿級
- `references/governance/doc-lifecycle.md`锛堟枃妗ｇ姸鎬佹満涓庡綊妗ｏ級
- `hooks/pre-commit`锛圔OM/CRLF/缂栫爜妫€鏌?+ 涓存椂鏂囦欢鎷︽埅 + dev-flow 鐘舵€佹鏌ワ級
- Phase 01/04 Required Reading 杩藉姞 doc-lifecycle 寮曠敤
- Phase 06 Required Reading 杩藉姞 refactor-discipline 寮曠敤
- Phase 12 Required Reading 杩藉姞 feedback-lifecycle 寮曠敤
- `.dev-flow.config.example.md` 鏂板 `refactor_discipline` / `feedback_lifecycle` / `output_paths` 閰嶇疆瀛楁
- `scripts/doctor.sh` + `doctor.ps1` 杩藉姞 Python 渚濊禆妫€娴?
- `scripts/install.sh` + `install.ps1` 杩藉姞 pre-commit hook 閮ㄧ讲姝ラ

#### 鍙樻洿
- Phase Required Reading 閬靛惊"椤圭洰绾т紭鍏?鈫?dev-flow 鍐呯疆鍏滃簳"鐨勫姞杞戒紭鍏堢骇
- 娉涘寲璐ㄩ噺鏍囧噯锛氭墍鏈?governance 鏂囦欢涓嶅惈浠讳綍椤圭洰鐗瑰畾鍚嶈瘝/鍛戒护/璺緞

---

## [2.0.2] - 2026-05-15

### E2E 鏂规硶璁哄悎骞?+ 闃舵瑙ｈ€?

#### 鏂板
- E2E skill 娑堣垂涓婃父浜х墿锛坉esign/test-doc/plan锛夎€岄潪鐙珛鐢熸垚娴嬭瘯鐢ㄤ緥
- 5 涓?E2E 妯℃澘浠庨鏋跺崌绾т负瀹屾暣妯℃澘锛坰pec.js 735 琛屻€乤pi-chain 361 琛屻€乼est-plan 406 琛屻€乷perations-manual 143 琛屻€乥usiness-flow 64 琛岋級
- e2e Phase 08 閲嶆瀯锛? Phase 鈫?5 Phase + 鏉′欢鍒嗘敮锛堟爣鍑嗘ā寮忓姞杞戒笂娓镐骇鐗?/ 鐙珛妯″紡鍒嗘瀽閬楃暀绯荤粺锛?
- test-doc Phase 03 鏂板 P0/P1/P2 鍒嗙骇妯″瀷銆佸洓瑕佺礌 OK 鍒ゅ畾銆侀€氱敤娴嬭瘯鍘熷垯鏉冨▉瀹氫箟
- implement Phase 06 鏂板 Step 0 鐜鑷 Checklist锛? 椤癸級
- commit Phase 10 鏂板 checkpoint tag 鐢熷懡鍛ㄦ湡绠＄悊
- verify Phase 08b 鏄庣‘涓?e2e 鑱岃矗鍒嗙晫锛氬鐢ㄤ骇鐗┿€佷笉閲嶈窇 Playwright
- `helpers/e2e-playwright-patterns.md` 鈥?10 涓?Playwright 瀹炴垬妯″紡閫熸煡

#### 鍙樻洿
- E2E 浠?8 Phase 绮剧畝涓?5 Phase锛屾秷闄や笌涓婃父闃舵鐨勯噸澶嶅垎鏋?
- verifiers/e2e.md 鍐呭鍚堝苟鑷?skills/dev-flow-e2e/锛寁erifiers 鐩綍鍥炲綊 3 涓獙璇佸櫒

---

## [2.0.1] - 2026-05-15

### 鏂规硶璁烘繁搴︽暣鍚?+ Full Iron Law

#### 鏂板
- 13 涓瓙 skill SKILL.md 浠庨鏋跺崌绾т负瀹屾暣鍙墽琛屾寚浠ゆ枃妗ｏ紙~800 鈫?~2400 琛岋級
- 绮剧偧鏁村悎 superpowers 10 涓?skill 鍏ㄩ儴鏂规硶璁猴紙TDD/骞惰璋冨害/楠岃瘉閾佸緥/绯荤粺鍖栬皟璇曠瓑锛?
- `_common.md` 澧炲己锛氬畬鏁?Gate Function + 4 闃舵璋冭瘯娴佺▼ + Rationalization Prevention
- `/dev-flow:full` Iron Law锛歞esign 浜や簰纭 鈫?鏃犱汉鍊煎畧鑷姩鎵ц锛屼笉寰楄烦杩囦换浣曢樁娈?

#### 淇
- E2E 璺敱椤哄簭閿欒
- 鍐茬獊澶勭悊鏂囨。寮曠敤缂哄け
- 璺緞寮曠敤淇

---

## [2.0.0] - 2026-05-14

### 澶氬钩鍙版彃浠?+ 涓撳缁勬祦绋?

#### 鏂板
- Claude Code / Codex / Cursor / Gemini CLI / Copilot CLI / OpenCode 澶氬钩鍙板叆鍙ｃ€?
- `skills/dev-flow-*` 瀛?skill 鎷嗗垎锛岄€傞厤 Codex 鐩存帴璇诲彇 skill 鏂囦欢鐨勬墽琛屾柟寮忋€?
- Codex multi-agent 涓撳缁勮鏄庯紱鏈惎鐢ㄦ椂闄嶇骇涓茶瀹℃煡銆?
- PowerShell `doctor.ps1`锛屾敮鎸佹病鏈?Git Bash 鐨?Windows 鐢ㄦ埛瀹屾垚浣撴銆?

#### 鍙樻洿
- quick / standard / full 璺敱涓?phase 鍓嶇疆鏉′欢瀵归綈銆?
- 杩愯鎬佸涔犳暟鎹粺涓€娌夋穩鍒伴」鐩牴 `.dev-flow/learnings.md` / `.dev-flow/metrics.md`銆?
- update 娴佺▼缁熶竴璇诲彇 `package.json` version锛屼笉鍐嶄緷璧栦笉瀛樺湪鐨?`.version`銆?

#### 淇
- Windows PowerShell 瀹夎鏃剁己灏?bash 瀵艰嚧 doctor 鐩存帴澶辫触鐨勯棶棰樸€?
- 閰嶇疆妯℃澘绀轰緥鍊兼湭鏀逛絾 doctor 浠嶆樉绀哄畬鍏ㄩ€氳繃鐨勯棶棰樸€?
- E2E 閰嶇疆涓?`test_accounts` 椤跺眰瀛楁涓?`config.e2e.test_accounts` 寮曠敤涓嶄竴鑷寸殑闂銆?

---

## [1.2.0] - 2026-05-10

### 閫氱敤鎻掍欢鍖栭噸鏋勶紙Breaking Change锛?

#### 鏂板
- `.dev-flow.config.example.md`锛?30 琛岄厤缃?schema 绀轰緥锛堥」鐩€氳繃姝ら€傞厤锛?
- `verifiers/` 鐩綍锛? 涓富鍔ㄩ獙璇佹祦绋嬶紙build / quality-gate / schema-preflight锛?
- `patterns/` 鐩綍锛? 涓寜 stack 鍚敤鐨勪唬鐮佹ā寮忥紙mybatis / vue2-element / jdk8-compat / ruoyi-error / fullstack-module / coding-standards锛?
- `helpers/` 鐩綍锛? 涓伐鍏凤紙module-nav / db-query / e2e-playwright-patterns锛?
- `references/` 鐩綍锛氳缁嗚鍒欙紙auto-mode / learning-pipeline锛?
- `phases/_common.md`锛氭秷闄?12 涓?phase 鏂囦欢鐨?boilerplate 閲嶅
- `scripts/install.sh` + `install.ps1` + `doctor.sh`锛氫竴閿畨瑁?+ 浣撴

#### 鍙樻洿
- **瑙ｈ€?71 澶?JS-CIM 纭紪鐮?* 鈫?閰嶇疆鍗犱綅绗?`{{config.*}}`锛?1 涓枃浠讹級
- SKILL.md 384 鈫?138 琛岋紙鐦﹁韩 64%锛?
- description 鏀逛负瑙﹀彂寮忥紙"Use when..." 鍏抽敭璇嶅垪琛級
- 13 涓」鐩骇 L1 skill **涓嶅啀澶栭儴渚濊禆**锛屽叏閮ㄥ唴宓屽埌 dev-flow 鍐呴儴
- 瀛︿範鏈哄埗锛氬幓闄?鑷姩淇敼 prompts/* 鏂囦欢"琛屼负锛屾敼涓哄彧杈撳嚭寤鸿鎻愮ず

#### 绉婚櫎
- Phase 10 搂7.3 鑷姩妯℃澘浼樺寲锛堣嚜淇敼 skill 鏂囦欢锛屽畨鍏ㄩ闄╋級
- learnings.md 鍏ㄩ噺鍔犺浇锛堟敼涓烘寜 phase 鏍囩 Grep 鍖归厤锛?

#### 淇
- 鏃狅紙鏃犲姛鑳芥€?bug 淇锛?

#### 鍏煎鎬?
- 鉁?鍚戝悗鍏煎锛氱幇鏈?`/dev-flow:*` 鍛戒护璺敱淇濇寔
- 鉁?鍚戝悗鍏煎锛歠low-state 妯℃澘鏍煎紡涓嶅彉
- 鈿狅笍 椤圭洰渚ч渶鏂板 `.dev-flow/config.md`锛堜笉瀛樺湪鍒?dev-flow 鍚姩鏃跺紩瀵肩敤鎴峰鍒讹級

---

## [1.1.0] - 2026-04-XX

### Phase 鑷寘鍚寲

- 鍚?phase 鑷寘鍚彲鎵ц鎸囦护锛屼笉鍐嶈皟鐢ㄥ閮?skill
- 浠?e2e-test 淇濈暀涓虹嫭绔嬩笂娓镐緷璧?

---

## [1.0.0] - 2026-XX-XX

鍒濈増鍙戝竷銆?
