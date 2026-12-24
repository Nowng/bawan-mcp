# Phase 1 實施計畫 — 1a TA-Lib 指標引擎＋1b 篩選 universe 修復

- 日期：2026-12-18
- 權威來源：`../../../docs/design/2026-12-18-bawan-ta-algo-roadmap-plan.md` §4 Phase 1（使用者裁決 m15401 全數拍板）
- 基準：master 23dde64、237 tools、suite 3036 passed/221 deselected/1 xfailed、talib 0.8.4 已裝於 .venv

## §1R 1a 執行清單

- pyproject：新 extra `[indicators]` = `TA-Lib>=0.8.4`（optional-dependencies 模式照 backtesting/research 註解格式）。
- `bawan/technical/` 新 wrapper 模組（import-linter「Technical layers forward-only」契約：新模組未列層→不受約束，但不得反向引 service 以下層之上的東西）。
- 工具：
  - `technical_indicator_info`：目錄，`talib.get_function_groups()` 驅動（含每組函式清單＋bawan 策展子集標記）。
  - `technical_compute_indicator`：策展子集（~40 函式起步）dispatch、OHLCV 輸入驗證、warmup NaN 處理（前置 NaN 修剪後回傳對齊原長度的序列）。
- 既有 8 公式 vs TA-Lib golden parity fixtures（ddof 對齊：bawan BOLL 用 pandas `.std()` ddof=1、TA-Lib 用母體 ddof=0 → fixture 須對齊；wrapper 層統一 ddof 策略並寫進 spec/檔案）。
- extra 缺席契約：`technical/__init__.py` `talib.is_available()` 真→configure+register；假→logger.warning（零 talib 工具註冊，一句警告）。ta_tools 現有 wiring 不動。
- talib 資料 seam：直接用 PriceHistorySource（同 technical/service.py Constructor seam），warmup floor `_MIN_HISTORY_CALENDAR_DAYS=400`（mirror service.py:72）。
- 收尾文件計數：README「237 個 MCP 工具」→241；README:176 技術分析 6→8；README:171 market_data 143→145；skills/bawan-mcp.md 新增 4 個 ### 條目＋分類計數；skills/bawan-stock-analysis.md 技術段補 TA-Lib 工具；../bawan/FEATURE-MAP.md 補記；ledger 追加 Phase 1 節；prompts.py 不改（無 exhaustive 工具清單）；registry SOURCE_TAGS 已含 bawan.technical/bawan.market_data→不改。

## §2R 1b 設計（2026-12-18 二次勘察：maverick 原始碼實測驗證後定案；取代原 §2 設計與第一版 §2R）

### 勘察更正 #2（第一版 §2R 前提有誤，如實記錄）
- 第一版 §2R 宣稱「maverick 沒有 lock_history_state / reserve_history_generation / CAS commit / history_refreshed_at / history_generation，三個測試檔不存在」——**錯誤**。實測（2026-12-18）：
  - `maverick-mcp/maverick/market_data/data.py`：MD_PRICE_BARS:44、lock_history_state:204、reserve_history_generation:224（coalesce+1＋returning）、commit_history_snapshot:234（generation 不符→raise，CAS）、cached_date_range:256、read_price_range、write_price_bars、get_or_create_stock（savepoint race guard）；MD_STOCKS 已含 history_refreshed_at:40／history_generation:41。
  - `maverick-mcp/maverick/market_data/service.py`：完整 smart-cache 管線——_DEFAULT_HISTORY_LOOKBACK_DAYS=365:41、_default_calendar:54、_trading_days:213、_read_range:228、_prepare_history:232、_validate_history:253、_commit_history:294、get_price_history:306。
  - `maverick-mcp/tests/market_data/`：test_history_refresh.py（12 tests）、test_history_concurrency.py（5 tests）、test_history_calendars.py（7 tests）全部存在。
- 第一版 §2R「不移植 md_price_bars、簡化 universe_writer」設計**作廢**；最終設計＝**faithful port**（roadmap 1b spec 來源引用的就是 maverick data.py:1-270 全檔＋三測試檔）。

### 最終 1b 設計（faithful port）
- **新檔** `bawan-mcp/bawan/market_data/price_history_store.py`：MD_PRICE_BARS（定義在 universe.METADATA 上——import universe 的 METADATA/MD_STOCKS，單一 ensure_schema 建兩表；不改 universe.py）＋CAS 原語移植（_to_date、_empty_price_frame、get_or_create_stock、lock_history_state、reserve_history_generation、commit_history_snapshot、cached_date_range、read_price_range、write_price_bars）。
- **新檔** `bawan-mcp/bawan/market_data/trading_calendar.py`：`_trading_days` seam 照 maverick port（duck：物件有 `.schedule(start_date=,end_date=)` 用其 index，否則 callable(start,end)；`_to_plain_date` 正規化 tz→date；sorted set）；production calendar＝TWSETradingCalendar（lazy 按年 cache、holidaySchedule API、失敗 loudly raise、**不** silent fallback bdays）。
  - 分類規則（2027 全 29 列逐列驗證）：closure＝(Name 含「無交易」或「休市」OR Description 含「放假」或「補假」)AND Name 不含「開始交易」/「最後交易」；交易日＝Mon–Fri bdays−closure。「開始/最後交易日」列為資訊性交易日。
  - 未決矛盾：bawan simple.py:93-107 formatter 把 holidaySchedule items 當 dict（item.get("Name")）；早期勘察說列是 [ISO日期,Name,Description] 陣列 → **實作前 live probe 確認 shapes**。
  - 颱風 caveat：holidaySchedule 無 ad-hoc closure→Incomplete 假陽性；maverick 同 inheriting→port inherits、檔案記錄、測試不涵蓋。
- **新檔** `bawan-mcp/bawan/market_data/services/price_history.py`：`PriceHistoryService(engine, provider, client=None, calendar=None, clock=None)`——port maverick service.py history 段（smart cache：trading_days→cached→missing 才 fetch envelope→write back→重讀；_validate_history；CAS commit；provider 例外→freshness 不動）。_MARKET_TIMEZONE=ZoneInfo("Asia/Taipei")（maverick America/New_York 之對應）。
  - **D3 裁決（provider end 語義）**：maverick yf end exclusive（fetch 到 end+1d）；bawan PriceHistoryAdapter end **inclusive**（filter start<=bar.day<=end）。port：service 直接呼叫 provider.get_price_history(symbol, start, end)（視窗相同）；ported tests 斷言 call args==(symbol,start,end)（非 end+1d）。+1d shim 否決（inclusive 下多收一日→validation 假陽性）。
- **新檔** `bawan-mcp/bawan/market_data/history/price_history.py`：工具層——port maverick tools.py 語義（configure/_require_service/_parse_date/_price_history_payload＋market_data_get_price_history／market_data_get_price_history_batch；read_only annotations；錯誤回 {"status":"error","error":...}；batch：壞日期整批失敗、超 batch_max 整批失敗（"Too many tickers: {n} exceeds the batch limit of {max}"）、逐 ticker try/except 隔離、success_count）。
- **history/__init__.py wiring**（照 screening/__init__.py 模式）：lazy import→get_platform_settings→create_engine_from_settings→PriceHistoryAdapter(client or TWSEAPIClient.get_instance())→configure(PriceHistoryService(engine, adapter, calendar=TWSETradingCalendar(client)))→register。import-linter 無 market_data→technical 禁令（roadmap 定案「包既有 adapter」）。
- `bawan/market_data/types.py` 加 PRICE_COLUMNS／HistoryState／HistoryRefresh（port maverick types.py history 段）。
- `_EMPTY_UNIVERSE_ERROR`（screening/tools.py:20-30）文字**不改**（已精確引用兩工具名；工具落地後幽靈問題自解）。
- 測試：新建 `bawan-mcp/tests/market_data/`（__init__.py＋conftest.py）；port test_history_refresh.py→test_price_history_refresh.py、test_history_concurrency.py→test_price_history_concurrency.py、test_history_calendars.py→test_price_history_calendar.py（6 交易所 mcal 矩陣→TWSE fake payloads＋分類規則測試＋injected-calendar override 保留）。全部 offline（fake calendar＋fake provider；分類規則用 fake payload，不打真實 API）。

### 收尾固定動作
registry/prompts/skills 六檔/README/FEATURE-MAP 更新、ledger 記錄（含 plan §2R 前提更正、D3 偏差）、conventional commits（zh-TW）、verify_citations＋全量 suite＋lint-imports＋ruff(changed)＋live probe 全綠後才回報。