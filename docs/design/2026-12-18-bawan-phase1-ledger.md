# Phase 1 ledger — 1a 指標引擎 (TA-Lib) ＋ 1b 價格歷史堆疊移植

Design/plan: ../../../docs/design/2026-12-18-bawan-phase1-indicators-universe-plan.md（§1R＝1a、§2R＝1b，權威）。
Roadmap: ../../../docs/design/2026-12-18-bawan-ta-algo-roadmap-plan.md §4 Phase 1。
Spec nodes: bawan.taalgo.{indicator-engine,screening-universe-fix}（store root=stock/.wagui/stores/bawan，已 confirmed）。
User authorization: m15494（9 節點確認）＋ m15605（「你的 tool_call 沒有成功，請繼續完成開發工作」）。
Baseline: master 23dde64、237 tools、suite 3036 passed/221 deselected/1 xfailed、talib 0.8.4 已裝 .venv。

## 開工前更正（recorded rulings）

- **plan §2R 前提更正**：磁碟 plan 舊版宣稱 maverick 無 CAS/lock_history_state/history 欄位、三個測試檔不存在——實測推翻（grep 命中、檔案存在）。最終設計＝faithful port maverick 完整價格歷史堆疊。
- **D3 end-day 裁決**：bawan PriceHistoryAdapter end **inclusive**（maverick yf exclusive 才加 +1d）→ ported service 直接呼叫 provider.get_price_history(symbol, start, end)，不加 1d；ported tests 斷言 call args==(symbol,start,end)。
- **holidaySchedule API 實測（2026-12-18 live probe）**：回傳 dict 列（Name/Date/Weekday/Description），**Date 為民國紀年 7 碼**（"1160101"＝2027-01-01，year=int(Date[:3])+1911）——plan 舊註記「date 欄 ISO」有誤。Weekday 為中文字元。2027 全年 29 列 payload 存 tests/market_data/fixtures/holiday_schedule_2027.json。
- **日曆分類規則（2027 全 29 列逐列驗證）**：closure＝(Name 含「無交易」或「休市」OR Description 含「放假」或「補假」) AND Name 不含「開始交易」/「最後交易」；交易日＝Mon–Fri − closures。「開始/最後交易日」列＝資訊性交易日。2027 實測：26 closures、3 informational trading days。
- **Direct-to-master 慣例**：沿用本 repo 既有裁示（所有 phase 均 direct commit master），覆蓋 executing-plans skill 的 branch 要求。

## 1a — TA-Lib indicator engine（worker del_mxse11vv_hyis，exit 0）

**Commit: fe7b221** `feat(technical): Phase 1a TA-Lib 指標引擎`（11 files、+4139）。

- 新增 `bawan/technical/talib_tools.py`：`technical_indicator_info`（get_function_groups() 驅動 catalog）＋`technical_compute_indicator`（策展 40 函式 dispatch）＋`configure_talib_client()`/`talib_available()`/`register()`。
- 策展清單（40）：MA 11（SMA,EMA,WMA,DEMA,TEMA,TRIMA,KAMA,HMA,T3,MAMA,VWMA）・Momentum 12（RSI,STOCH,STOCHF,WILLR,CCI,ROC,MOM,CMO,PSY,APO,PPO,TSI）・Volume 5（OBV,AD,ADOSC,MFI,CMF）・Volatility 7（BBANDS,STDDEV,ATR,NATR,TRANGE,SAR,AROON）・DI 4（ADX,ADXR,PLUS_DI,MINUS_DI）・Other 1（ULTOSC）。BIAS 不在 TA-Lib（catalog 記錄）；MTM＝MOM alias。
- ddof 裁決：population σ（ddof=0）對齊 TA-Lib BBANDS/STDDEV；既有 `frame_indicators.bollinger`（pandas ddof=1）**不改**；golden fixtures 記錄 σ_sample=σ_pop·√(n/(n−1)) 關係與結構性差異（indicators.rsi 盤整市 100 vs TA-Lib 50、臺股式 EMA-seeded KD vs SMA-smoothed STOCH、frame-level ewm MACD/ATR vs Wilder/EMA-seed variants）——以 fixture tolerances/metadata 記錄，不修正既有公式。
- 缺席契約：`register_tools` 於 talib 不可用時零 TA-Lib 工具＋一句 warning（照 backtest/research 模式）；`tests/contract/test_technical_init.py` 六→八工具。
- ORCHESTRATOR VERIFIED（本人跑）：tests/technical＋contract init **36 passed**；test_tools_registration **18 passed @239**；ruff format clean；ruff check 僅 2×BLE001（talib_tools.py tool body `except Exception`）——基線 ta_tools.py 本身 4×BLE001，依 P3a 先例 tolerate；manual sanity 8 tools（worker 報告）。
- Deviation：**uv.lock 未 relock**——`uv lock --offline` 失敗（無網路、TA-Lib 不在 cache）；[indicators] extra 已宣告於 pyproject、TA-Lib 0.8.4 已裝 .venv，有網路時補 relock。

## 1b — price-history store + TWSE calendar port（worker del_mxse11vv_979v，exit 0）

**Commit: 983264c** `feat(market_data): Phase 1b 價格歷史堆疊移植（CAS 快取＋TWSE 交易日曆）`（18 files、+2024/−28）。

新增檔案：
- `bawan/market_data/price_history_store.py`：MD_PRICE_BARS（建於 universe.METADATA/MD_STOCKS 之上，單一 ensure_schema 建兩表）＋maverick CAS 原語 faithful port：`lock_history_state`／`reserve_history_generation`（coalesce+1 RETURNING）／`commit_history_snapshot`（generation 不符→raise superseded）／`read_price_range`／`write_price_bars`。
- `bawan/market_data/trading_calendar.py`：`TWSETradingCalendar`（自建，使用者裁示只加 TA-Lib→不用 pandas_market_calendars）：holidaySchedule API 按年 lazy cache closure、上述分類規則、API 失敗 loudly raise（不 silent bdays fallback）、`MARKET_TIMEZONE=Asia/Taipei`、`_trading_days(start,end,calendar)` duck-typed seam 照 port。
- `bawan/market_data/services/price_history.py`：`PriceHistoryService`＝maverick service.py history 半部 faithful port（`_trading_days`／`_read_range`／`_prepare_history`／`_validate_history`／`_commit_history`／`get_price_history` smart cache：trading_days→cached→missing 才 fetch→write back→重讀；`_DEFAULT_HISTORY_LOOKBACK_DAYS=365`）；provider seam＝`PriceHistoryAdapter`（constructor-injected，market_data 不 import technical 外溢）。
- `bawan/market_data/history/price_history.py`：工具層 `market_data_get_price_history`／`market_data_get_price_history_batch`（`_HISTORY_BATCH_MAX=50`、顯式 `mcp.tool(name=...)` 註冊、錯誤回 `{"status":"error",...}` dict、batch per-ticker 隔離）。

修改檔案：
- `bawan/market_data/history/__init__.py`：lazy wiring（screening R8 模式）——package 層零 DB/網路 import，register_tools 內才 resolve engine/provider/service 並 configure。
- `bawan/market_data/types.py`：新增 `PRICE_COLUMNS`／`HistoryState`／`HistoryRefresh`。
- `tests/market_data/`（新目錄）：port maverick 三測試檔＋工具層測試共 **41 passed**（test_history_refresh／test_history_concurrency／test_history_calendars＋fixtures/holiday_schedule_2027.json）。
- `tests/contract/test_history_simple.py`：`HISTORY_GROUP_TOOLS` 11→13（含兩新工具名）；順手整檔 ruff fix（HEAD 既有 I001＋format debt 實測確認）。
- `tests/macro/test_tools_registration.py`：計數 239→241。

Deviation／裁決記錄：
- **Lazy schema（實作裁決，screening 先例 `bawan/screening/service.py:97-111`）**：constructor 不碰 DB（plan 原設計 constructor ensure_schema）——註冊契約測試（tests/unit/test_db.py `_schema_created` memoization）會偵測到 eager DDL；改為首次 `get_price_history` 時在 asyncio lock 下 `_ensure_schema`（services/price_history.py:92-99，:190 呼叫點）。
- **D3 end-day**：見上方開工前更正（inclusive、不加 +1d）。
- **日曆**：見上方開工前更正（自建 TWSETradingCalendar、ROC 紀年 probe 更正、 loudly raise）。

Gates（integrator 驗證）：
- `pytest tests/market_data/` **41 passed**；`tests/contract/test_history_simple.py`＋`tests/unit/test_db.py`＋`tests/market_data/` 合跑 **69 passed**。
- 全量 suite **3107 passed, 221 deselected, 1 xfailed**（206.55s；注意：跑全量必須 PATH 含 .venv/bin，否則 5 支 import-linter contract test 因找不到 lint-imports 失敗＝環境因素）。
- `lint-imports`：**11 kept, 0 broken**。
- `ruff check`／`ruff format --check`（全部 changed files）：全綠。
- 工具總數 237 → **241**（registration contract test 鎖住）。

## 收尾（integrator）

- [x] tests/macro/test_tools_registration.py 計數 237→241
- [x] README 工具數 237→241；market_data 143→145；技術分析 6→8
- [x] skills/bawan-mcp.md 4 個新條目＋索引/對照表/標題計數；skills/bawan-stock-analysis.md 技術段補 TA-Lib
- [x] ../bawan/FEATURE-MAP.md 補記（M 節 Phase 1＋A1 註記更新＋匯總表技術列）
- [x] 全量 gates：suite 3107 passed＋lint-imports 11 kept＋ruff changed 全綠＋verify_citations（見下）
- [x] fresh-context review（acp_delegate reviewer）——結果見下方 review 段
- [x] commit master（zh-TW conventional）

## Review（fresh-context，收尾後）

- reviewer runId `del_mxsj8i85_w5v7`（審 23dde64..983264c，含 1a fe7b221＋1b 983264c；30m 逾時但報告完整）。
- **結論：無 blocker、無 major；1 minor＋3 nits＋3 informational。**CAS 原語 10 函式 difflib 驗證與 maverick 同構；service port 逐字等價；錯誤路徑（validate raise→generation 消耗但 bars/freshness 不動、commit exception→rollback 原子）均有測試證明；日曆分類規則測試逐標記斷言；API 失敗 loudly raise 無 silent fallback；5 項 accepted deviations 全部 honored。
- **M1+N1（已修，commit 512d5e5）**：`trading_calendar._to_plain_date` collapse 掉 maverick 的 `datetime` 分支（自訂 plain-callable calendar 回傳 datetime 時 `sorted()` TypeError；shipped code 不可達但 fidelity regression）→還原為 maverick 三段式（Timestamp→datetime→date）。
- **N2（已修，同 commit）**：talib_tools 註解引用 service.py:72→:74（doc-only drift）。
- **N3（不修，inherited）**：`end = date.today()` server-local——與既有 `technical/service.py:198` 同款慣例，reviewer 明示非 Phase 1 regression；若修須兩處一起修（可路經 calendar tz）。
- **I1-I3（informational，無動作）**：read_only_hint 為全 repo 慣例；closures cache 跨執行緒寫入 GIL 保護、最況重複 fetch（maverick 同款）；全量 suite 需 PATH 含 .venv/bin 否則 5 支 layer contract test 環境性失敗（reviewer 實測 PATH 修正後全過，含 test_technical_layers——新 wiring 遵守所有 import-linter 契約）。
- Gates（修復後）：tests/market_data＋technical＋contract 合跑 **84 passed**；ruff format clean（2×BLE001 為既有基線）。Commit **512d5e5** `fix(review): 還原 _to_plain_date datetime 分支＋修正 service.py 行號引用`。

## verify_citations

- 第一次 full verify（2026-12-18）：**271/275 = 98.55%**，4 個 digest_mismatch：
  - `bawan.macro.twei-merge.docs-merge`（bawan-mcp.md 1-1938→1-2107、README.md 1-260→1-270：772bd55 macro_ rename＋983264c Phase 1b 檔案更新，content 合法演進）
  - `bawan.research.provider-anue`（contract §7.2 行號位移 211-283→219-291；digest 不變 0f70f718…，ddcff0d 在上方插入行）
  - `bawan.research.provider-finmind`（§7.1 124-210→124-218；ddcff0d 對齊 FinMind v4 schema 合法更新內文）
  - `bawan.taalgo.grid-slippage-fix`（engine.py 303-400→371-491；舊 digest c5323973… 實測比對 23dde64^ 完全吻合＝引用記錄於 pre-fix 檔案，fix commit 移動行號；新 range 為 post-fix optimize_parameters 含 :439 slippage=settings.slippage）
- 4 節點已 upsert 更新 citations＋review notes（記錄 drift 來源 commit）。
- 第二次 full verify（2026-12-18）：**275/275 = 100%**，0 bad。