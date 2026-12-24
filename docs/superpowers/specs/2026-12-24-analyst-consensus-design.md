# Yahoo 法人共識資料（分析師 EPS 預估、目標價、評等）設計

日期：2026-12-24
狀態：草案（待使用者確認）
關聯 spec：`bawan.analyst.consensus`、`bawan.analyst.coverage-audit`、`bawan.analyst.source-tag`

## 背景與目標

bawan-mcp 目前所有外部資料源均為官方/公開 API（TWSE、TPEX、MOPS、集保、投信投顧公會、
國發會、央行、財政部、金管會等），**沒有法人/券商共識預估資料**（分析師 EPS 預估、
目標價、評等）。使用者需求：

1. 提供「法人/券商共識預估 EPS、目標價、評等」的查詢工具。
2. 盤點既有 watchlist 對新資料源的覆蓋率（覆蓋盤點指令碼）。

## 資料源選型

### 候選源比較（2026-12-24 網路調查＋實測）

| 來源 | 內含 | 取得難度 | 結論 |
|------|------|----------|------|
| TWSE/TPEx OpenAPI | 無法人共識欄位 | — | 不可用 |
| cnyes 投資頭條 | FactSet 共識（如 2330 目標價中位數 3500） | 頁面反爬、無公開 API | 否 |
| ToAlpha / CMoney / Anue 理財網 | 完整法人預估 | 無公開 API、登入牆、反爬 | 否 |
| Fugle / Goodinfo | 大戶/主力＋法人 | 部分需登入 | 否 |
| **Yahoo Finance quoteSummary v10** | financialData（目標價/評等/覆蓋數）、earningsTrend（分期 EPS 預估）、recommendationTrend（評等分佈） | 公開 JSON，cookie+crumb 握手即可（實測透過） | **採用** |

### 實測事實（2026-12-24，釘死於 fixture）

- 握手三步：GET `https://fc.yahoo.com/`（404 但 Set-Cookie `A3=`）→ GET
  `https://query1.finance.yahoo.com/v1/test/getcrumb`（帶 cookie，回傳 crumb 字串）→
  GET `https://query1.finance.yahoo.com/v10/finance/quoteSummary/{symbol}?modules=financialData,earningsTrend,recommendationTrend&crumb={crumb}`。
- 實測樣本：2330.TW（200，7426 bytes，35 位分析師，strong_buy，目標價均值 3422.71）、
  3529.TWO（200，7 位，strong_buy）。fixture：
  - `tests/fixtures/yahoo_analyst/quoteSummary_2330_tw.json`
  - `tests/fixtures/yahoo_analyst/quoteSummary_3529_two.json`
- 欄位結構：
  - `financialData`：`targetMeanPrice`/`targetMedianPrice`/`targetHighPrice`/`targetLowPrice`、
    `currentPrice`、`recommendationKey`（strong_buy…）、`recommendationMean`（1–5）、
    `numberOfAnalystOpinions`、`financialCurrency`（TWD）。數值均為 `{"raw": float, "fmt": str}`。
  - `earningsTrend.trend[]`：period 為 `0q`/`+1q`/`0y`/`+1y`；每期
    `earningsEstimate.{avg, high, low, numberOfAnalysts, yearAgoEps, growth}`（同為 raw/fmt 結構）。
  - `recommendationTrend.trends[]`：每期 strongBuy/buy/hold/sell/strongSell 計數。
- 代號字尾行為：3529.TWO 200（TPEx）、6443.TWO 404 `{"quoteSummary":{"error":{"code":"Not Found"}}}`、
  3130.TW/3036.TW 200。即 **HTTP 404（body 為 JSON error）＝Yahoo 無此代號**；200 但欄位 null＝有覆蓋但稀疏。
- `fetch_bytes` 只回 bytes 不回 status code → 404 偵測須靠 body JSON 的 `error.code == "Not Found"`。

## 架構決策

### D1：新增 tool-domain 套件 `bawan/analyst/`（而非掛在 market_data 下）

`registry.SOURCE_TAGS` 以最長 dot-prefix 匹配，`bawan.market_data` 的 tag 是 `{twse, tpex}`。
若把 yahoo 掛進 market_data 套件，當使用者用 `show_only_sources` 關閉 twse/tpex 時，
**整個 market_data 工具（含 yahoo 共識）會被連動隱藏**。既有先例：`bawan.scheduler`、
`bawan.research_loop` 皆為獨立網域、各自宣告 SOURCE_TAGS（空 tag）。故新建 `bawan/analyst/`。

### D2：Yahoo 客戶端落 `bawan/sources/yahoo_analyst/`，重用 `TWSEAPIClient`

- 復用 `TWSEAPIClient.fetch_bytes()`（絕對 URL、支援 headers）→ 自動獲得
  throttle/circuit-breaker/TTL cache/single-flight。
- `throttle_key()` 取 host 後三標：`query1.finance.yahoo.com` → `yahoo.com`，
  自然成為獨立節流桶（REQUEST_INTERVAL=0.5s），不與 TWSE 互搶配額。
- 握手（cookie＋crumb）用專屬 `requests.Session`（stateful、不進 cache），
  `threading.Lock` 保護；crumb/cookie 失效（回應非 JSON 或 error）時重新握手一次。
- quoteSummary 用 `fetch_bytes(cache_ttl=86400)`（共識資料日更即可）。

### D3：symbol 轉換規則（bawan 裸代號 → Yahoo 字尾，2026-12-24 實測驗證）

**兩邊編碼對照（實測證據）：**

| bawan 內部 | Yahoo 編碼 | 實測結果 |
|---|---|---|
| 裸 4 碼普通股（如 "2330"） | `2330.TW` | 200 ✓（臺積電） |
| 裸 4 碼上櫃股（如 "3529"） | `3529.TWO` | `.TW` 404、`.TWO` 200 ✓（易威 eMemory） |
| 裸 6 碼 ETF（如 "006208"） | `006208.TW` | 200 ✓ |
| 英數債券 ETF（如 "00713B"） | — | `00713B.TW` 404；**`00713.TW` 是另一檔 ETF**（元大高股息低波動）——不可去字母 |
| TWSE/TPEx 代號空間 | — | 不重疊（3529/6443 各自只在一邊命中），`.TW` 優先 fallback 安全 |

**規則（寫死在 `resolve_symbol`＋client）：**

1. 輸入正規化：strip、upper；已含字尾（`.TW`/`.TWO`）照字用（單候補）。
2. 裸代號（數字或英數皆可）：先試 `.TW`，body 為 `error.code == "Not Found"` 時改試 `.TWO`；
   兩者皆 404 → 拋 `InvalidArgument`（中文訊息：Yahoo 查無此代號，請確認上市/上櫃）。
3. **禁止 stripping/改寫英數字**：`00713B` 只試 `00713B.TW`/`00713B.TWO`，兩者 404 即 miss。
   去字母會誤指到不同標的（00713.TW＝高股息低波動 ETF ≠ 00713B 債券 ETF），
   錯資料比缺資料更危險。
4. 解析結果（裸代號→完整符號）進 in-process dict 網存（字尾歸屬穩定，不加 TTL）。
5. 工具輸出會 echo 解析後的完整 Yahoo 符號（如「2330.TW」），讓引用端可追溯。
6. TPEx 股第一次會多浪費一次 404 請求——可接受（解析結果有網存，且 yahoo.com 獨立節流桶）。

### D4：MCP 工具 `get_analyst_consensus(symbol: str) -> str`

- 位置：`bawan/analyst/tools.py`＋`bawan/analyst/__init__.py`（`register_tools(mcp)`，
  模式對齊 `bawan/market_data/company/`）。
- `@handle_api_errors()`、中文 docstring、回中文格式化文字（目標價/評等/分期 EPS/覆蓋數），
  尾行必附來源註記：「Yahoo Finance 第三方彙總（非交易所官方資料）＋快照時間」。
- 全域工具總數斷言 `tests/macro/test_tools_registration.py` 264 → 265。

### D5：registry 新增 yahoo source 與 tag

- `SOURCES["yahoo"] = "Yahoo 奇摩股市"`；`SOURCE_TAGS["bawan.analyst"] = frozenset({"yahoo"})`。

### D6：覆蓋盤點指令碼 `bawan/analyst/audit.py`（`python -m bawan.analyst.audit`）

- 輸入：`--watchlist <name>`（預設：讀 bawan.db 的 `watchlists`/`watchlist_items` 表，
  import `bawan.portfolio.watchlist.WATCHLIST_ITEMS`＋`bawan.platform.db.read_only_session_scope`，
  engine 組法對齊 `bawan/screening/__init__.py:24-30`）或命令列直接給 symbols。
- 核心純函式 `audit_symbols(symbols, fetcher, *, thin_threshold=3) -> list[AuditRow]`
  （fetcher 注入，測試用 fake，不打真實 API）。
- 每檔輸出：解析後符號、覆蓋狀態（hit / thin（分析師 < 3 人）/ miss）、覆蓋人數、
  0y/+1y EPS、目標價均值、評等。末尾統計摘要（hit/thin/miss 幾檔、覆蓋率）。
- 跨網域 import（analyst→portfolio.watchlist 資料表）無契約禁止
  （import-linter forbidden 契約皆約束各網域 core **向外**import；先例：research 讀 technical
  有顯式 P3c R6 註解）。指令碼加註解說明。

### D7：資料語義與標註紀律

- 所有金額/分數以 `Decimal(str(raw))` 呈現（`bawan.platform.parse.decimal_or_none` 可用於 fmt 前處理；
  raw 為 float，轉 Decimal 時用 `Decimal(str(raw))` 避免二進位誤差）。
- Yahoo 共識為**第三方彙總**（各家券商/法人預估的聚合），與交易所官方資料位階不同，
  工具輸出與 audit 報表皆須明確標註，避免與 ToAlpha/cnyes（FactSet）口徑混淆。

## 非目標（YAGNI）

- 不做評等異動歷史（recommendationTrend 只取近月分佈）。
- 不做逐家券商明細（Yahoo 本就只給聚合）。
- 不做 DB 落地/排程更新（TTL 86400 的 in-memory cache 已足；audit 指令碼為一次性盤點）。
- 不碰 cnyes/ToAlpha/CMoney 等反爬來源。

## 測試策略

- `tests/analyst/`（新目錄）：
  - `test_client.py`：fixture 驅動（2330.TW/3529.TWO）——parse 純函式、字尾解析 fallback
    （404 body → .TWO）、握手重試、error 傳播。
  - `test_tools.py`：ToolRegistrar over FakeMCP（對齊 tests/contract/ 慣例）——工具註冊、
    tags == {yahoo}、中文輸出含來源註記。
  - `test_audit.py`：fake fetcher——hit/thin/miss 分類、摘要統計。
  - `test_live.py`：`@pytest.mark.integration`（預設被 `-m "not integration"` 排除）——
    真實 API smoke（2330.TW 共識非空）。
- 回歸：全量 pytest、ruff（line-length 100）、import-linter 13 契約、macro 註冊測試（265）。

## 風險

| 風險 | 緩解 |
|------|------|
| Yahoo 反爬升級（cookie/crumb 機制變革） | 客戶端集中於 `sources/yahoo_analyst/`，握手失敗明確拋錯；integration 測試可 更早發現 |
| 覆蓋率不明（部分上櫃股 Yahoo 無資料） | audit 指令碼先盤點，工具端 miss 時給明確中文提示 |
| 第三方口徑與券商報告不同 | 輸出明確標註「Yahoo Finance 彙總」 |