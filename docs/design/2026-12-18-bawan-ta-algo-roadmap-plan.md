# bawan 技術分析／演演算法交易增修 — 開發計畫評估與路線圖

- 日期：2026-12-18
- 輸入規格：`stock/../../../docs/design/2026-12-18-bawan-ta-algo-capability-gap.md`（缺口分析，使用者已全數核准）
- 裁示來源：m15351（P1 通用指標→引入 TA-Lib/pandas-ta；P1 修復篩選 universe；P2 合併式組合回測＋多時間框架 resample＋PyPortfolioOpt；P3 因子研究工具包＋盤中資料源＋選擇權 IV/Greeks＋排程器；修補 engine.py grid slippage）
- **裁決記錄（2026-12-18，m15401）：六案全數拍板，見 §5；盤中即時報價/分析（原 Phase 3b）暫緩**
- 存放慣例：跟隨 session 慣例置於 `stock/bawan/`（非 docs/superpowers/plans/）
- 現況基準：237 tools、suite 3036 passed/221 deselected/1 xfailed、macro.db 581MB、vectorbt 1.2.2 已裝、Python 3.13.14（x86_64）

---

## 1. 評估總結（每項裁示 → 建議方案）

| # | 專案 | 評估結論 | 建議方案 |
|---|------|----------|----------|
| 1 | 通用指標工具 | **pandas-ta 否決**（見 §2.1）；**TA-Lib 0.8.4 可行**（本機 wheel 實測存在） | 引入 `TA-Lib>=0.8.4` 成新 extra `[indicators]`；bawan 只做 wrapper＋目錄工具，不重寫公式 |
| 2 | 修復篩選 universe | 缺口比預期小：`get_price_history` 服務層**已存在**（portfolio/market_adapter.py:100、technical/price_adapter.py:49，TWSE live 後復權日線）；缺的是 (a) MCP 工具註冊、(b) md_stocks 寫入器 | 由 **maverick-mcp（本地 repo）逆向**移植 tools.py:52–80＋service.py:306＋data.py refresh 邏輯；註冊 `market_data_get_price_history(_batch)` |
| 3 | 合併式組合回測 | vectorbt 1.2.2 `Portfolio.from_signals` 原生收序列（本機 introspect 驗證：close 引數型別含 `Sequence[...]`）→ 多資產合併淨值曲線**零新依賴** | engine.py 新增 multi-asset 模式＋`backtest_portfolio` 升級為合併式（保留獨立平均模式為選項） |
| 4 | 多時間框架 resample | pandas 原生 `resample`；先支援日→週/月，盤中資料到位後自動擴充套件分K→日K | 新工具 `technical_resample`（OHLCV 聚合規則：開/高/低/收/量） |
| 5 | PyPortfolioOpt | 1.6.0（MIT）可用但拖 **cvxpy＋scipy＋scikit-learn＋scikit-base**（重） | 接受為 optional extra `[portfolio-opt]`；沿用 backtesting 的「extra 缺席→零工具註冊＋一句警告」可用性契約；逆向取其最佳化器語義寫進 spec |
| 6 | 因子研究工具包 | alphalens-reloaded 0.5.1 依賴重（matplotlib/seaborn/IPython/empyrical）；AlphaPurify 1.0.6 拖 polars/duckdb（與 bawan pandas 疊不同棧） | **自建輕量工具包**，複用 macro_derive 多序列對齊骨架（使用者已提示）；以 wagui 逆向 **alphalens-reloaded** 萃取方法論規格（IC/分位/換手）當 spec 來源，不加執行期依賴 |
| 7 | 盤中資料源 | FinMind `TaiwanStockKBar`（分K）＝**Sponsor 方案限定**（NT$999/月；個股 2018-12-07~now；單日請求制；Sponsor 6,000 req/h） | **使用者決策點**：升級 token 或延後。若升級：逐日增量 sync→本地 SQLite/Parquet→分K工具＋餵 resample |
| 8 | 選擇權 IV/Greeks | bawan 已有 TAIFEX DailyOptionsDelta（delta 可做交叉驗證）；缺選項成交/ settles 價來源（FinMind 選擇權日成交資訊/交易明細表，tier 待查；TAIFEX openapi 待探） | 先做**資料源探測**（FinMind tier 實測＋TAIFEX endpoint 盤點）→ Black-76 純 numpy 実作（牛頓法解 IV，不引 scipy）→ IV 曲面/Greeks 工具；無資料源則降級為「只出 Greeks（用 delta 外推）＋延後 IV」 |
| 9 | 排程器 | APScheduler 3.11.3（stable，依賴僅 tzlocal） | optional extra `[scheduler]`：行程內 BackgroundScheduler（env 定義 jobs：macro_sync 夜間、universe refresh）＋ CLI one-shot 模式供外部 cron 取用 |
| 10 | grid slippage 修補 | engine.py:334 run_backtest 有傳 `slippage=settings.slippage`；optimize_parameters grid 迴圈漏傳（docstring 明言係保留 maverick legacy quirk「以速度換保真度」）→ 最佳化結果過度樂觀 | 小修：grid 迴圈補傳 `settings.slippage`＋改 docstring＋測試；spec 節點記錄「刻意偏離 maverick parity（使用者裁示）」 |

## 2. 選型驗證證據（2026-12-18 實測）

### 2.1 pandas-ta 否決理由
- GitHub `twopirllc/pandas-ta` **404**（Internet Archive 2025-06-25 已測得 404）。
- PyPI 版本歷史被清除；最後 release 0.4.71b0（2025-09-14）仍是 beta；套件所有權 twopirllc→amortizer 移轉（`xgboosted/pandas-ta-classic` issue #30）。
- 官方 Known Issues：≤0.3.14b 有 numpy 2.x 相容問題。
- 結論：供應鏈風險＋無維護，**不作依賴**。bawan 既有 8 公式為 pandas-ta talib=False 語義的逐字重實現＋golden fixtures，不受影響；parity 交叉驗證改用 TA-Lib 當基準。

### 2.2 TA-Lib 可行證據
- PyPI `TA-Lib` 最新 **0.8.4**，requires_python >=3.9，執行期依賴**僅 numpy**。
- 0.6.5 起 wheel 內含 C 庫（免編譯、免另裝 C library）；本機實測 PyPI 存在 `ta_lib-0.8.4-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl`（＝本機平臺 cp313/x86_64）。
- 涵蓋 ~230 指標/10 類目＋60  Candlestick patterns；`TA-Lib.get_function_groups()` 可自動產生目錄。
- **Parity 注意**：bawan BOLL 用 pandas `.std()`（ddof=1），TA-Lib 用母體標準差（ddof=0）→ 交叉驗證 fixture 須對齊 ddof；RSI(Wilder)/SMA/EMA/MACD 應數值吻合，逐函式標記 parity 狀態寫進 catalog spec。

### 2.3 其他版本事實
- PyPortfolioOpt **1.6.0**（MIT）：deps = cvxpy>=1.1.19, numpy>=1.26,<3, pandas>=1.0,<4, scikit-base<0.14, scikit-learn>=0.24.1, scipy>=1.3.0。
- alphalens-reloaded **0.5.1**（Apache-2.0，活躍）：deps 含 matplotlib/seaborn/statsmodels/IPython/empyrical-reloaded → 太重在伺服器端。
- AlphaPurify **1.0.6**（MIT，2026-07 活躍）：polars/duckdb/plotly/pyarrow 棧 → 與 bawan pandas 疊異構，不引。
- APScheduler **3.11.3**（PyPI stable 現行版）：deps 僅 tzlocal。
- vectorbt **1.2.2**（已裝）：`Portfolio.from_signals(close=…, entries=…, exits=…)` close 型別含 `Sequence`/二維輸入 → 多資產原生支援（本機 introspect 驗證）。
- FinMind 分層：Free 47 種/600 req/h；Backer 84 種；**Sponsor 103 種**（含 `TaiwanStockKBar` 分K，只限 Sponsor，單日請求，個股 2018-12-07~now、TAIEX 2005~now）。

## 3. wagui 逆向計畫（使用者指示：找驗證過 repo → 逆向萃取規格 → 引入需要部分）

| 逆向目標 | 來源 | 萃取什麼 | 落點 |
|----------|------|----------|------|
| maverick-mcp（**本地已有**） | `stock/maverick-mcp/maverick/market_data/{tools.py:52–80, service.py:306+, data.py}`＋tests/{test_history_refresh, test_history_concurrency, test_history_calendars}.py | 幽靈工具行為規格（引數/回傳/md_stocks refresh 語義、併發護欄、日曆處理） | `bawan.taalgo.screening-universe-fix` |
| TA-Lib/ta-lib-python（GitHub clone） | 函式簽名＋docstring（引數語義、lookback、price 欄位對映） | 目錄規格：bawan 擬暴露之策展子集（~40 函式起步）逐條 spec＋golden fixtures 基準 | `bawan.taalgo.indicator-engine` |
| roofline101/PyPortfolioOpt | 最佳化器實作（max_sharpe/min_vol/efficient_risk/HRP 目標函式與約束） | 最佳化器語義規格（哪些 objective 進 bawan、輸入需求、失敗模式） | `bawan.taalgo.portfolio-optimizer` |
| stefan-jansen/alphalens-reloaded | factor 分析方法論（IC 計算、quantile 構建、turnover、cleaning） | 自建工具包的方法論規格（實作引用語義、不加依賴） | `bawan.taalgo.factor-research-toolkit` |
| （不逆向）vectorbt / APScheduler / FinMind | 已為依賴／檔案充分／服務型 API | 直接引用檔案＋本機 introspect 證據寫 spec | 各對應節點 |

流程沿用 twei 合併模式：每 phase 先寫 spec 節點（含 source digest）→ `verify_citations` 全綠 → 使用者 confirm gate（review_submit）→ 實作（TDD）→ gates（suite/lint-imports/ruff/live probe）→ ledger＋commit → 回報。

## 4. 階段劃分（每階段獨立可交付；開工時各寫一份詳細實施計畫）

### Phase 0 — quick win：grid slippage 修補（0.5 天）
- engine.py `optimize_parameters` grid 迴圈補傳 `slippage=settings.slippage`（對齊 :334）；docstring 移除「legacy quirk preserved」改為裁示記錄；新增測試：同引數下 slippage>0 時最佳化指標單調劣化／與 run_backtest 一致。
- spec 節點：`bawan.taalgo.grid-slippage-fix`（記錄刻意偏離 maverick parity）。

### Phase 1 — P1 雙主軸（可平行；各 2–3 天）
- **1a 指標引擎**：extra `[indicators]`=TA-Lib；`bawan/technical/` 新 wrapper 模組（import-linter「Technical layers forward-only」契約須守）；工具：`technical_indicator_info`（目錄，`get_function_groups()` 驅動）、`technical_compute_indicator`（策展子集 dispatch、OHLCV 驗證、warmup NaN 處理）；既有 8 公式 vs TA-Lib golden parity fixtures（ddof 對齊）；extra 缺席→零工具＋警告契約。
- **1b 篩選 universe 修復**：逆向 maverick-mcp 移植 → 註冊 `market_data_get_price_history`＋`market_data_get_price_history_batch`（包既有 adapter）；md_stocks 寫入器（history_refreshed_at/history_generation＋併發/日曆語義照 maverick tests）；此後 `run_screen_*` 全鏈路 live 可用；移除/改寫 `_EMPTY_UNIVERSE_ERROR` 文案。

### Phase 2 — P2（3–5 天）
- **2a 合併式組合回測**：engine.py multi-asset 模式（close/entries/exits 序列 → 單一合併 Portfolio）；`backtest_portfolio` 增加 `mode="combined"|"independent"`（預設 combined，舊行為保留為選項）；stats 彙總改合併淨值曲線匯出。
- **2b PyPortfolioOpt**：extra `[portfolio-opt]`；工具 `portfolio_optimize`（objective: max_sharpe/min_volatility/efficient_risk/hrp；輸入＝程式碼清單＋歷史視窗；輸出＝權重＋前緣診斷）；先做逆向 spec 再實作。
- **2c resample**：`technical_resample`（any OHLCV frame→更低頻：日→W/M 先行；分K→日等盤中到位即生效）。

### Phase 3 — P3（每項獨立 gate；總計 1.5–3 週）
- **3a 因子研究工具包**（3–5 天）：自建，複用 macro_derive `_aligned_series` 對齊骨架；指標：前瞻報酬、IC（Spearman/Pearson 逐期）、分位組合報酬、因子衰減、跨因子相關；方法論規格逆向自 alphalens-reloaded。✅ 裁決：自建 ok。
- **3b 盤中資料源**：⛔ **暫緩（2026-12-18 裁決）**——盤中即時報價、分析功能暫緩，不升 Sponsor；2c resample 僅做日→週/月。未來解凍條件：使用者升級 FinMind Sponsor。
- **3c 選擇權 IV/Greeks**（3–5 天，**待資料源探測**）：探測（FinMind 選擇權日成交 tier 實測＋TAIFEX openapi 盤點）→ Black-76 純 numpy pricer（牛頓法 IV，不引 scipy）→ `options_implied_volatility`/`options_greeks`/IV 曲面；以既有 DailyOptionsDelta 交叉驗證 delta。✅ 裁決：降級預案接受（探測失敗先交付 pricer＋Greeks，IV 曲面延後）。
- **3d 排程器**（1–2 天）：extra `[scheduler]`＝APScheduler 3.11.3；env 定義 jobs（macro_sync 夜間、universe 每日 refresh）；CLI one-shot 供 cron；狀態查詢工具 `system_scheduler_status`。✅ 裁決：行程內 APScheduler。

### 每階段收尾（固定動作）
registry/prompts/skills 六檔/README/FEATURE-MAP 更新、ledger 記錄、conventional commits（zh-TW）、`verify_citations`＋全量 suite＋lint-imports＋ruff(changed)＋live probe 全綠後才回報。

## 5. 使用者裁決（2026-12-18 已全部拍板，m15401）

1. **TA-Lib 定案** → ✅ 「只引進 TA-Lib」（pandas-ta 否決照案）。
2. **盤中資料源** → ✅ 「盤中即時報價、分析功能暫緩」：Phase 3b 暫緩，不升 Sponsor；不建 spec 節點，解凍留待未來裁示。
3. **因子工具包自建**（不加依賴、逆向 alphalens-reloaded 方法論當 spec）→ ✅ ok。
4. **PyPortfolioOpt 依賴重量**走 optional extra `[portfolio-opt]` → ✅ ok。
5. **排程器形態** → ✅ 行程內 APScheduler（外加 CLI one-shot 供 cron）。
6. **IV/Greeks 降級預案**（探測失敗先交付 pricer＋Greeks、IV 曲面延後）→ ✅ 接受。

## 6. 風險與緩解

| 風險 | 緩解 |
|------|------|
| TA-Lib BOLL/波動類 ddof 語義與 bawan 既有公式不一致 | parity fixture 逐函式標記；wrapper 層統一 ddof 策略並寫進 spec |
| PyPortfolioOpt 拖 cvxpy 增加安裝重量/衝突 | optional extra 隔離；缺席時零工具契約；import-linter 防跨棧引用 |
| FinMind 分K 單日請求制＋資料量大 → sync 慢 | 逐日增量＋本地快取＋僅 sync watchlist/universe 子集 |
| 選項價格資料源不存在或 tier 不足 | 探測先行（3c 第一步），降級預案 §5.6 |
| 多資產合併回測改變 `backtest_portfolio` 預設行為→舊測試漂移 | 保留 independent 模式＋測試雙軌；spec 記錄行為變更 |
| 工具數上升稀釋 LLM 選擇品質 | 每 phase 更新 prompts/skills 分類；目錄型工具（info）減少散工具 |

---

*本檔案為路線圖級評估；各 Phase 開工前另寫 TDD 級詳細實施計畫（writing-plans 格式），spec 節點於 wagui store（root=`stock/.wagui/stores/bawan`）建立並經 confirm gate。*