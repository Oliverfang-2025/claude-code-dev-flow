# E2E Playwright 妯″紡閫熸煡

> 10 涓疄鎴?Playwright 妯″紡锛屼緵 E2E 娴嬭瘯缂栧啓鏃跺揩閫熷弬鑰冦€?> 瀹屾暣鏂规硶璁鸿 `skills/dev-flow-e2e/SKILL.md`銆?
## 1. Toast 绔炴€佸鐞?
Toast 娑堝け蹇紝闇€鍦ㄦ秷澶卞墠鎴浘/鏂█銆?
```
// 鐢?waitForSelector 绛夊緟 Toast 鍑虹幇锛屼笉鐢?sleep
await page.waitForSelector('.el-message', { timeout: 5000 });
const text = await page.locator('.el-message').textContent();
// 绔嬪嵆鎴浘锛孴oast 鍙兘 3s 鍚庢秷澶?await page.screenshot({ path: 'toast-proof.png' });
```

**Anti-pattern锛?* `await page.waitForTimeout(3000)` 鈥?涓嶅彲闈狅紝鍦ㄦ參鐜涓婁粛鍙兘閿欒繃銆?
## 2. Date 搴忓垪鍖?
鍓嶅悗绔棩鏈熸牸寮忎笉涓€鑷存椂锛屽彂閫?鏂█蹇呴』缁熶竴銆?
```
// 鍓嶇 date-picker 杈撳嚭 '2026-05-18'锛屽悗绔湡鏈?'2026/05/18'
const dateStr = '2026-05-18';
const formatted = dateStr.replace(/-/g, '/');

// 鏂█鏃舵瘮杈冩爣鍑嗗寲鍚庣殑鍊?const cellText = await cell.textContent();
assert(cellText.includes(formatted));
```

**娉ㄦ剰锛?* 妫€鏌?`value-format` 閰嶇疆锛屼笉鍚?date-picker 鍙兘杈撳嚭涓嶅悓鏍煎紡銆?
## 3. 鐪熷疄鐐瑰嚮

浼樺厛浣跨敤 Playwright 鐪熷疄鐐瑰嚮锛岃€岄潪 JS 绋嬪簭鍖栬Е鍙戙€?
```
// 濂斤細鐪熷疄娴忚鍣ㄧ偣鍑?await page.locator('.el-button').click();

// 涓嶅ソ锛氱▼搴忓寲瑙﹀彂锛堜笉瑙﹀彂 mousedown/mouseup锛?await page.evaluate(el => el.click(), element);
```

**浣曟椂鐢?evaluate锛?* 浠呭綋鍏冪礌琚伄鎸℃棤娉曠湡瀹炵偣鍑绘椂锛屼綔涓烘渶鍚庢墜娈点€?
## 4. 浼氳瘽澶嶇敤

澶氭祴璇曞鐢ㄧ櫥褰曠姸鎬侊紝閬垮厤姣忔閲嶆柊鐧诲綍銆?
```
// setup: 鐧诲綍骞朵繚瀛樼姸鎬?await page.goto('/login');
await page.fill('[placeholder*="鐢ㄦ埛鍚?]', username);
await page.fill('[placeholder*="瀵嗙爜"]', password);
await page.click('button:has-text("鐧诲綍")');
await page.context().storageState({ path: 'auth.json' });

// 鍚庣画娴嬭瘯澶嶇敤
const context = await browser.newContext({ storageState: 'auth.json' });
```

## 5. 琛ㄥ崟濉啓

鏍规嵁鎺т欢绫诲瀷閫夋嫨姝ｇ‘鐨勫～鍐欐柟寮忋€?
| 鎺т欢 | 鏂规硶 | 绀轰緥 |
|------|------|------|
| 鏅€氳緭鍏?| `fill()` | `await locator.fill('鏂囨湰')` |
| 閫愬瓧杈撳叆 | `type()` | `await locator.type('鎼滅储璇?)` |
| 涓嬫媺閫夋嫨 | `selectOption()` | `await select.selectOption({ label: '閫夐」' })` |
| 澶嶉€夋 | `check()` | `await locator.check()` |
| 鍗曢€夋 | `click()` | `await locator.click()` |

**娉ㄦ剰锛?* readonly/disabled 瀛楁绂佹 `fill()`锛屽繀椤婚€氳繃涓婃父鑱斿姩瑙﹀彂銆?
## 6. 绛夊緟缃戠粶绌洪棽

鍦ㄥ叧閿搷浣滃悗绛夊緟缃戠粶璇锋眰瀹屾垚銆?
```
// 鎻愪氦琛ㄥ崟鍚庣瓑寰呮墍鏈?XHR 瀹屾垚
await page.click('button:has-text("鎻愪氦")');
await page.waitForLoadState('networkidle');
```

**鏃舵満锛?* 鎻愪氦/淇濆瓨/鍒犻櫎鍚庛€?*涓嶇敤浜庯細** 椤甸潰鍔犺浇锛堢敤 `waitForSelector` 鏇寸簿纭級銆?
## 7. 涓嬫媺閫夋嫨

蹇呴』閫夋嫨鍏蜂綋椤瑰苟鏂█閫変腑鎬併€?
```
await page.locator('.el-select').click();
await page.locator('.el-select-dropdown__item').filter({ hasText: '鐩爣閫夐」' }).click();
// 鏂█閫変腑鎬?await expect(page.locator('.el-select .el-tag')).toContainText('鐩爣閫夐」');
```

**Anti-pattern锛?* 浠呭睍寮€涓嬫媺涓嶉€夋嫨銆?
## 8. 鏂囦欢涓婁紶

浣跨敤 `setInputFiles()` 澶勭悊鏂囦欢涓婁紶銆?
```
const fileInput = page.locator('input[type="file"]');
await fileInput.setInputFiles(path.join(__dirname, 'test-data.xlsx'));

// 濡傞渶涓婁紶澶氭枃浠?await fileInput.setInputFiles([
  path.join(__dirname, 'file1.xlsx'),
  path.join(__dirname, 'file2.xlsx'),
]);
```

## 9. iframe 澶勭悊

宓屽 iframe 涓畾浣嶅厓绱犻渶鍏堣幏鍙?frame銆?
```
const frame = page.frameLocator('iframe[src*="/preview"]');
await frame.locator('#target-element').click();

// 澶氬眰宓屽
const innerFrame = frame.frameLocator('.nested-iframe');
await innerFrame.locator('#deep-element').fill('鍊?);
```

## 10. 澶氭爣绛鹃〉

鏂扮獥鍙?鏍囩椤甸渶鐩戝惉 popup 浜嬩欢銆?
```
const [newPage] = await Promise.all([
  page.waitForEvent('popup'),
  page.click('a[target="_blank"]'),
]);
await newPage.waitForLoadState('domcontentloaded');
// 鍦ㄦ柊椤甸潰鎿嶄綔
await newPage.locator('.detail-title').waitFor();
```

## 閫氱敤鍘熷垯

- **瀹氫綅浼樺厛绾э細** 涓氬姟 placeholder 鈫?琛ㄥ崟 label 鈫?鏄惧紡 selector
- **绛夊緟绛栫暐锛?* condition-based锛堢瓑鍏冪礌/缃戠粶锛夛紝涓嶇敤鍥哄畾 timeout
- **鏂█蹇呴』锛?* 姣忔鎿嶄綔鍚庢柇瑷€缁撴灉锛屼笉闈?涓嬩竴姝ヨ兘璧伴€?鍙嶅悜鎺ㄦ柇
- **鎴浘鐣欒瘉锛?* 鍏抽敭姝ラ鎴浘锛屽け璐ユ椂鑷姩鎴浘
