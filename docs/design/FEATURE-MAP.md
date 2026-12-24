# bawan 功能分類清單（twsemcp × maverick）

> 目的：為新專案 **bawan**（對應臺灣上市、上櫃、期貨、選擇權商品）整理兩個既有 spec store 的功能分類。
> 原則：**功能重疊處以 twsemcp 為優先參照**；maverick 的市場agnostic功能列為「可採用候選」。
>
> 來源：
> - `.wagui/stores/twsemcp`（272 條功能規格：tools 137 / sources 67 / utils 38 / prompts 12 / toolkit 10 / services 6 / server 1 / unit 1）
> - `.wagui/stores/maverick`（468 條功能規格：backtesting 121 / portfolio 98 / research 70 / market-data 40 / platform 39 / technical 32 / evals 29 / screening 24 / server 8 / tools 4 / scripts 3）
> - 產生日期：2026-12-12

---

## A. 市場資料層（Market Data）

| # | 功能領域 | twsemcp（優先） | maverick | 判定 |
|---|---------|----------------|----------|------|
| A1 | 價格歷史 / OHLCV | `sources.twse.*`、`sources.tpex.*`、`services.price-series.*`（含除權息調整 `adjust-bars`）、`tools.history.*`（約 20 支）、`tools.otc.history.*` | `market-data.fetchers.history`、`service.get-price-history`、`tools.get-price-history(-batch)`（yfinance 來源） | **重疊 → twsemcp 優先**（官方 TWSE/TPEx 來源＋還原調整）；maverick 的「快取世代的 reserve/commit」寫入模式已於 Phase 1b 移植（`market_data/price_history_store.py`＋`services/price_history.py`） |
| A2 | 即時報價 | `tools.realtime.stock-info.get-realtime-quote`、`services.market-snapshot.*` | `market-data.service.get-quote`、`tools.get-quote`（TTL 快取） | **重疊 → twsemcp 優先**；maverick 的 TTL 網格快取策略可參考 |
| A3 | 指數行情 | `tools.market.indices.*`（Taiwan50、Formosa、總報酬）、`sources.twse.mi-index.*`、`tools.history.exright-day-trading-indices.get-market-index-info`、`tools.otc.index.*` | `service.get-indices-summary`、`index-quote-from-frame` | **重疊 → twsemcp 優先** |
| A4 | 個股基本面 / 財務報表 | `tools.mops.*`（資產負債表、損益、現金流、月營收、董監持股、庫藏股、董監事會）、`sources.mops.*` | `market-data.service.get-fundamentals`（yfinance info 對映） | **重疊 → twsemcp 優先**（MOPS 官方公開資訊觀測站） |
| A5 | 匯率 / 總經指標 | `tools.macro.exchange-rates.*`（CBC）、`tools.macro.ndc-indicators.*`（PMI、景氣燈號） | 無 | **twsemcp 特有** |
| A6 | ETF 資料 | `tools.etf.*`（NAV、 holdings(SITCA)、基本資料、月統計）、`tools.trading.etf.*` | 無 | **twsemcp 特有** |
| A7 | 交易行事曆 / 休市 | `tools.other.get-market-holiday-schedule` | `market-data.service.default-calendar`（依 symbol 尾碼） | **重疊 → twsemcp 優先**（TW 曆法） |
| A8 | 美股/全球資料（yfinance、Finviz movers、VIX） | 無 | `market-data.fetchers.*`、`service.get-market-overview`、`get-movers`、`types.fear-level-from-vix` | **不在 bawan 網域 → 不採用**（2026-12-24 例外追加：Yahoo Finance quoteSummary 法人預估共識 `get_analyst_consensus`（bawan.analyst），僅限臺股代號之第三方彙總預估，非行情類） |

## B. 衍生品（期貨 / 選擇權）— bawan 核心，全部 twsemcp

| # | 功能 | twsemcp 規格 |
|---|------|-------------|
| B1 | 期貨/選擇權日報 | `tools.taifex.daily-market-report.*`、`sources.taifex.daily-report.*` |
| B2 | 機構/大戶部位 | `tools.taifex.futures-position.*`、`institutional-details.*`、`institutional-general.*`、`large-traders-oi.*`、`sources.taifex.institutional.*`、`large-traders.*` |
| B3 | 選擇權分析 | `tools.taifex.options-analytics.get-options-delta`、`get-options-oi-change`、`put-call-ratio.*` |
| B4 | 保證金 | `tools.taifex.margin.*`（指數型/個股） |
| B5 | 日內行情 | `tools.taifex.intraday.*`（tick→OHLCV、日/夜盤） |
| B6 | 交易統計 / 契約 | `tools.taifex.trading-statistics.*`、`utils.taifex.stock-futures-contracts`、`sources.taifex.ticks.*` |

maverick 無任何衍生品功能 → **全部以 twsemcp 為準**。

## C. 三大法人 / 籌碼面 — 全部 twsemcp 特有

- 上市法人：`sources.twse.t86.*`、`bfi82u.*`、`tools.history.institutional*.*`、`bfi82u.institutional-amounts`
- 上櫃法人：`sources.tpex.insti-*`、`tools.otc.history.get-otc-institutional`、`otc.institutional-summary.*`
- 外陸資：`tools.history.foreign-holdings-history.*`、`tools.market.foreign.*`、`sources.twse.mi-qfiis.*`、`tpex.qfii.*`
- 融資融券/借券：`tools.history.margin-balance.*`、`short-sale-lending.*`、`sources.twse.mi-margn.*`、`twt93u.*`、`twtasu.*`、`tools.trading.market.get-daily-securities-lending-volume`
- 內部人/股權分散：`tools.mops.insiders.*`、`tools.tdcc.shareholding-distribution.*`、`sources.tdcc.*`
- 鉅額/零股/當沖：`tools.history.block-trades-detail.*`、`sources.twse.bfiauu.*`、`tools.otc.odd-lot.*`、`history.exright-day-trading-indices.get-daily-day-trading-targets`、`tools.trading.market.get-top-20-volume-stocks`

maverick 無對應功能 → **全部以 twsemcp 為準**。

## D. 技術分析 — 部分重疊

| 專案 | twsemcp | maverick | 判定 |
|------|---------|----------|------|
| SMA / EMA / MACD / RSI / Bollinger | `utils.indicators.*`（5 支）＋`tools.analytics.price-tools.get-technical-indicators` | `technical.indicators.*`（同名 5 支） | **重疊 → twsemcp 優先** |
| KD（臺式）/ Stochastic | `utils.indicators.kd` | `technical.indicators.stochastic` | **重疊 → twsemcp 優先**（KD 為臺式慣例） |
| ADX / ATR | 無 | `technical.indicators.adx`、`atr` | **maverick 特有 → 建議採用**（市場agnostic） |
| 解讀標籤（trend 強度、支撐阻力、量能、outlook 綜合） | 無 | `technical.analysis.*`（8 支）＋`technical.service.*`＋`technical.tools.*` | **maverick 特有 → 建議採用**（對 TW 資料同樣適用） |

## E. 選股篩選 — 概念重疊、機制不同

| | twsemcp | maverick |
|--|---------|----------|
| 方式 | `tools.analytics.screening.get-stock-screener`（估值條件篩選）、`get-industry-peers`（同業比較）、`sort-rows` | `screening.*` 24 支：multi頭/空頭/供需三大 rubric、快照式（replace-screen-snapshot）、universe sweep |
| 判定 | **兩套並行（2026-12-12 決策）**：twsemcp 估值篩選＋maverick rubric 動能篩選皆納入 bawan 選股策略，**export 給 LLM 的介面拆成兩支獨立 API**（如 `bw_screen_value_*` 與 `bw_screen_momentum_*`）；maverick 側需適配 TW 資料源與 universe | |

## F. 回測 / 策略研究 — maverick 特有，bawan 主要採用候選

| # | 功能 | maverick 規格（121 支 backtesting） |
|---|------|-------------------------------------|
| F1 | 回測引擎 | `engine.run-backtest`、`extract-metrics/trades`、`validate-frame`、`service.run-backtest`、`backtest-portfolio` |
| F2 | 績效指標 | `engine.profit-factor`、`kelly-criterion`、`recovery-factor`、`risk-reward-ratio` |
| F3 | 策略目錄 | `strategies.signals.*`（momentum、mean-reversion、RSI、MACD、Bollinger、breakout、SMA/EMA crossover、volume-momentum、ensemble）、`strategies.templates.*`、`service.list-strategies` |
| F4 | 引數最佳化 | `engine.optimize-parameters`、`service.optimize-strategy`、`optimization.generate-param-grid` |
| F5 | Walk-forward | `service-walk-forward.walk-forward-analysis`、`service-support.generate-wf-summary` |
| F6 | Monte Carlo | `analysis.monte-carlo-simulation`、`service.monte-carlo-simulation` |
| F7 | 結果分析 | `analysis.*`（analyze、grade-performance 百分制、 strengths/weaknesses、recommendations、compare-strategies） |
| F8 | 自然語言策略解析 | `strategies.parser.parse-*`（含 `parse-with-llm`） |
| F9 | ML 策略（進階） | `strategies.ml.*`（adaptive、ensemble-voting、online-learning、regime-aware、regime-detector、feature-engineering、ml-predictor）＋`service-ml.*`＋`tools-ml.*`（約 45 支） |

- twsemcp 完全無回測功能 → **整塊採用 maverick**；需做「資料適配層」把 A1 的 TW OHLCV 餵給 engine（`service.fetch-frame` 是接點）。
- F9 ML 策略群組較重且依賴 regime detection（maverick 內建以 SPY 偵測 regime，見 G4）→ **是否採用列為討論項**。

## G. 投資組合 / 日記 / 風控 — maverick 特有，bawan 採用候選

| # | 功能 | maverick 規格（portfolio 98 支） |
|---|------|----------------------------------|
| G1 | 持倉帳本 | `portfolio.ledger.*`（add/remove-shares、position-value、portfolio-metrics、snapshot）、`portfolio.data.*`、`portfolio.service.*` |
| G2 | 交易日誌 | `portfolio.journal.*`（insert/close/read trades、strategy-performance）、`portfolio.service-journal.*` |
| G3 | 自選股 | `portfolio.watchlist.*`、`portfolio.service-watchlist.*`（含 brief） |
| G4 | 風控 | `portfolio.risk.*`（check-position-risk、regime-adjusted-size、alerts、dashboard）；注意 `detect-market-regime` 以 SPY 為基準 → **需適配為 TAIEX/加權指數** |
| G5 | 組合分析 | `portfolio.analysis.*`（compare-tickers、correlation-analysis、risk-adjusted-analysis 以 ATR 定倉） |
| G6 | MCP 工具層 | `portfolio.tools*.*`（約 25 支） |

- twsemcp 無組合管理功能 → **建議採用**（市場agnostic，僅需 G4 regime 基準與 ticker 格式適配）。

## H. 研究 / 情緒 / 綜合報告 — 2026-12-12 網路調查結果

maverick `research.*`（70 支）的架構：搜尋 provider（Exa/SearXNG）→ sentiment 分析 → 綜合報告 synthesis → 引用產生。
**調查結論（依使用者指示：找到臺股專屬來源就用，找不到就擱置）：**

### H1. 搜尋/新聞 provider — ✅ 找到臺股專屬來源，採用
| 來源 | 內容 | 存取方式 |
|------|------|---------|
| **FinMind**（開源，api.finmindtrade.com/api/v4） | `TaiwanStockNews` 等 3 種新聞資料集（date/stock_id/title/link/source，彙整 Yahoo TW 等；live 實測 2026-12-16：v4 回應僅 5 欄，無 content 欄位，provider 對映為空字串）；另有 75+ 資料集（價量/基本面/籌碼/衍生性商品） | REST＋token（有免費層）；官方提供 **llms.txt / Agent Skill / MCP** 整合 |
| **TWSE 官方 OpenAPI**（openapi.twse.com.tw） | `/news/newsList`（交易所新聞）、`/news/eventList`、`/opendata/t187ap04_L`（每日重大訊息）、`/announcement/punish` 等 | 官方免費 JSON |
| **Anue 鉅亨網** | 臺股新聞/報價公開 JSON | 免登入；開源庫 `w-dwdata-hub` 提供 fetchCnyes/fetchMoneydj/fetchStatementdog/fetchMops |
| **CMoney CMService**（SOAP） | GetStockRssNews（個股新聞）、GetDailyHeadlineArticles | SOAP API |
| **MoneyDJ / 財報狗 StatementDog** | 新聞列表/RSS | RSS＋爬蟲（w-dwdata-hub 已有現成函式） |

→ **bawan 採用（2026-12-15 修訂）**：SearXNG **保留**（使用者裁示：SearXNG 也能搜尋新聞，
不移除；verbatim port，self-hosted，`SEARXNG_BASE_URL` 設定已存在於
`bawan/research/config.py`）；FinMind（個股新聞，token 經環境變數 `FINMIND_API_TOKEN`，
嚴禁 hard-code）＋TWSE 官方（重大訊息/交易所新聞）＋Anue 公開 JSON 作為**新增**來源；
Exa 維持取消（使用者僅保留 SearXNG）；CMoney SOAP 不做；agent 圖架構沿用。

### H2. Sentiment 分析資料來源 — ❌ 無現成臺股專屬 API
- 官方/開放：data.gov.tw 有 TWSE P/C ratio 開放資料（CSV 免費）；TWMD（商業 API）有 options-sentiment、taifex-put-call-ratio — 但皆為**原始指標**，非情緒分析服務。
- 現成「情緒儀錶板」（breadthdaily 7 指標百分位、股譯 P/C＋小臺散戶多空比、MoodRing Z-score）皆為個人網站，**無 API、無授權**。
- MoneyDJ 散戶指標僅網頁。
- ⚠️ **自建選項**：bawan 已擁有全部原料（TAIFEX P/C ratio、融資融券、三大法人、當沖量 — twsemcp specs 已涵蓋）＋ H1 的新聞文字 → 可自建「臺股情緒指數」（百分位/Z-score 計分）＋ LLM 新聞情緒分析，無需外部來源。

### H3. 綜合報告資料來源 — ❌ 無臺股專屬研究報告 API
- TEJ API（api.tej.com.tw）為商業**資料表**服務（營運/財務/交易面），非研究報告；Tushare 的 research_report 介面屬中國 A 股市場。
- 財報狗/CMoney 報告無公開 API。
- ⚠️ **自建選項**：以 LLM 從 bawan 既有資料合成（MOPS 重大訊息＋財務報表＋H1 新聞＋法人說明會資料）— maverick `research.synthesis` 架構直接適用，僅需替換資料來源。

### H 判定
- **H1 搜尋/新聞：採用（2026-12-15 修訂）**：SearXNG 保留（可搜尋新聞，verbatim port）；
  FinMind＋TWSE 官方＋Anue 為新增來源；Exa 取消；maverick agent 架構保留。
- **H2/H3：2026-12-12 批准自建**（見決策記錄 #7）：H2 = 用自家 TAIFEX/TWSE/TPEx 資料計算情緒指數（百分位/Z-score）＋ LLM 新聞情緒分析；H3 = LLM 從 MOPS 重大訊息＋財報＋H1 新聞＋法說會資料合成綜合報告；maverick `research.sentiment`/`research.synthesis` 架構保留，僅替換資料來源。
- twsemcp `prompts.*`（12 支）：TW domain 分析 prompt 模板（個股基本面健康檢查、股息策略、外資分析、法人動向、投資篩選、市場熱門、盤前風險掃描、TAIFEX 衍生品、趨勢分析）→ **prompt 模板以 twsemcp 為準**。

## I. 平臺基礎設施 — 重疊 + maverick 補強

| # | 功能 | twsemcp | maverick | 判定 |
|---|------|---------|----------|------|
| I1 | HTTP 韌性（retry、circuit breaker、deadline） | `utils.http-transport.*`（Retry-After 政策）、`utils.circuit-breaker.*`、`utils.deadline.*`、`utils.api-client.*` | `platform.http.request-resilient`、`request-with-retry`、`acquire/call` | **概念重疊 → twsemcp 優先**（TW 網站實戰驗證）；maverick 版本可作備援參考 |
| I2 | 工具註冊框架 | `toolkit.factory.*`、`toolkit.decorators.*`、`tools.register`、`register-all-tools`、`response-limit`、`validation.on-call-tool` | `market-data.tools.register`、`screening.tools.register` 等各自 register | **重疊 → twsemcp 優先**（已在 TW 部署驗證的 factory 模式） |
| I3 | MCP server 組裝 | `server.health` | `server.app.*`（FastMCP、transport 選擇）、`assembly.build-server` | **重疊 → twsemcp 優先**；maverick 的 assembly 模式可參考 |
| I4 | 持久化儲存（DB） | 無（純 fetch-through） | `platform.db.*`（SQLAlchemy sync/async、SQLite FK、session scope、ensure-schema）、`platform.cache.*`（memory+redis 多層快取） | **maverick 特有 → 採用 F/G 時必須一併採用**（回測、日記、風控需要儲存） |
| I5 | LLM 設定 / 遙測 | 無 | `platform.llm.*`、`platform.telemetry.*`、`platform.serde.*` | **maverick 特有 → 若採用 F8/parse-with-llm 或 H 則需要** |
| I6 | 格式化 / 分頁 | `utils.formatters.*`、`utils.pagination.*`、`utils.date-helper.*` | 無對應 | **twsemcp 特有** |
| I7 | Agent 評測工具 | 無 | `evals.*`（29 支：review UI、judge、trace） | **2026-12-12 決策：bawan 自帶**；介面由本企劃先行定義（見決策記錄 #4） |
| I8 | 檔案目錄檢查 / 打包 | `tools.discover-tool-modules`、`show-only-sources` | `tools.check-docs-catalog.*`、`scripts.*` | 開發工具 → 各自保留原樣，不納入 bawan 規格 |

## J. 工作流 Prompt

- twsemcp `prompts.*`（12 支，TW domain）→ **優先**。
- maverick `server.prompts.*`（analyze-stock、review-portfolio、run-backtest-workflow 3 支）→ 與 F/G 繫結，**若採用 F/G 則一併採用**（需改寫為 TW 語境）。

## K. 其他 twsemcp 特有工具（maverick 無對應，全部保留）

公司新聞/重大訊息（`tools.company.news.*`、`sources.mops.major-news.*`）、ESG/公司治理（`tools.company.esg.*`、`basic-info.*`）、上市作業（`company.listing.*`）、股息/除權息日程（`tools.trading.dividend-schedule.*`、`sources.twse.twt49u.*`、`tpex.ex-daily-q.*`）、權證（`tools.trading.warrants.*` 4 支）、盤後/注意股/處置股（`tools.trading.market.*`、`otc.trading-halt.*`）、債券IEL redemption（`other.get-central-depository-bond-redemption`）、法人說明會（`mops.investor-conference.*`）、上櫃估值（`otc.valuation-holdings.*`）、市場快照（`services.market-snapshot.*`）。

> **移植狀態（2026-12-16，KF-C1–C5）**：K 節 15 支 never-spec'd `ListToolSpec` 工具已全數移植至 bawan——
> 9 支 `tools.trading.market.*`（`bawan/market_data/trading/market.py` `EXTRA_LIST_TOOLS`：首五日無漲跌幅、
> 暫停先賣後買當日沖銷歷史、跨市場成交、零股、注意股、鉅額月/年、外資首日上櫃、個股價格變動）＋
> 6 支 `company.basic-info.*`（`bawan/market_data/company/basic_info.py` `EXTRA_LIST_TOOLS`：經營權異動×3、
> 董監兼任、累積表決、股東提案行使）。範圍裁示見 `2026-12-15-bawan-integration-ksection-design.md`
> （m10825「2」＝擴充到 15 支；排除 `/block/BFIAUU_d` `get_block_trades_daily`）。54 支行為測試驗證（KF-C4），
> 工具總數 167 → 182。
>
> **移植狀態更新（2026-12-16，KF-D）**：執行時列舉（兩側 `build_server()`＋`list_tools()` 比較）證實
> 舊註記「K 節其餘家族仍未移植」有誤——新聞/上市作業/股息/權證/IEL/法說會/上櫃估值/市場快照 8 家族
> 早於 P2a–D/P3/P4 移植完成（位置見 `2026-12-16-bawan-ksection-remainder-plan.md` 家族表）。KF-D 補齊真實缺口：
> ESG `EXTRA_COMPANY_TOOLS` ×19（`market_data/company/esg.py`，verbatim 自 ref `tools/company/esg.py:12-49`）＋
> financials ×1（`market_data/company/financials.py` `EXTRA_COMPANY_TOOLS`）＋broker ×9（新模組
> `market_data/market/broker.py` `BROKER_TOOLS`）。工具總數 182 → 211；integration smoke 28 支全綠。
> 殘留缺口 12 支為既有裁示：`basic_info` ×11（P2a 衝突#1 明示延後）＋`get_block_trades_daily` ×1（m10825「2」排除）。
> 裁示與實測細節見 `2026-12-16-bawan-ksection-remainder-plan.md` 與 ledger KF-D 段。
>
> **移植狀態更新（2026-12-16，KF-E）**：`basic_info` SIMPLE_BASIC_INFO_TOOLS 剩餘 11 支全數補齊
> （`market_data/company/basic_info.py` `EXTRA_COMPANY_TOOLS`，verbatim 自 ref `tools/company/basic_info.py:102-129`；
> t187ap03_L/t187ap14_L 早於 P3e 移植）。工具總數 211 → 222；reference coverage 165/177 → **176/177**。
> 殘留缺口 1 支＝`get_block_trades_daily` ×1（m10825「2」排除，既有裁示）。
> 裁示與實測細節見 `2026-12-16-bawan-ksection-remainder-plan.md` KF-E 段與 ledger KF-E 段。

---

## L. twei 總經合併（2026-12-17）

同作者 MIT 專案 twei（7 官方來源本地 SQLite 快取 MCP server）全量合併為 `bawan/macro`：
15 支工具（命名 `macro_*`，裁示 m15163；原 m14535 `bawan_twei_` 案已撤，實測 0 撞名）、核心堆疊原樣移植＋fastmcp 註冊改寫。
全新 DB 重新 sync 等價比對全等（7 源 indicator/obs delta=0、樣本觀測同值、cbc 2024 digest 全等）；
15/15 live smoke OK；tests/macro 123 支（移植 105＋註冊契約 18）。工具總數 222 → **237**。
twei repo 凍存歸檔（freeze notice commit 3181699，history 保留）。細節見 `bawan-mcp/bawan/twei-merge-report.md`、
store 節點 `bawan.macro.twei-merge.*`（9 支 confirmed）與 ledger twei-merge 段。

---

## M. Phase 1 指標引擎＋價格歷史快取（2026-12-18）

Phase 1（plan `2026-12-18-bawan-phase1-indicators-universe-plan.md`，ledger 同名）分兩段落地：

- **1a TA-Lib 指標引擎**（commit fe7b221）：新 extra `[indicators]`（TA-Lib>=0.8.4，optional；缺席時零工具註冊＋
  一句警告，模式照 backtesting extra）＋`technical/talib_tools.py`：2 支工具——`technical_indicator_info`
  （`talib.get_function_groups()` 驅動型錄，40 個策展函式＋ddof 政策）＋`technical_compute_indicator`
  （策展子集 dispatch，暖機 NaN→null＋first_valid）。golden parity fixtures 對齊既有 8 公式（ddof 統一）。
  工具總數 237 → 239。
- **1b 價格歷史堆疊（universe 修復）**：maverick 完整堆疊 faithful port——`market_data/price_history_store.py`
  （MD_PRICE_BARS＋CAS lock/reserve/commit）、`services/price_history.py`（smart cache：交易日曆→快取→
  缺才 fetch→write back→重讀）、`trading_calendar.py`（TWSE holidaySchedule 自建日曆，API 失敗 loudly raise、
  不 silent bdays fallback）＋2 支工具 `market_data_get_price_history(-batch)`（≤50/批、per-ticker 隔離）。
  D3 裁決：bawan provider end inclusive → 不加 maverick 的 +1d shim。工具總數 239 → **241**。
  測試：tests/market_data 24 支（port maverick 三檔＋工具層）；全量 suite 3107 passed。

---

## N. Phase 2 演演算法移植（2026-12-18）

Phase 2（plan `2026-12-18-bawan-phase2-plan.md`，ledger `2026-12-18-bawan-phase2-ledger.md`）分三段落地，源頭為 maverick `backtesting.*` 與 `PyPortfolioOpt/`：

- **§2A 聯合組合回測**（commit b63a49a）：`backtest/engine.run_combined_backtest`（vectorbt
  `from_signals(cash_sharing=True, group_by=True, size_type="percent")`，現金共享逐日聯合模擬）；
  `service.backtest_portfolio` 新增 `mode` 引數，預設改 `"combined"`＝**刻意行為變更**
  （舊呼叫端顯式遷移 `"independent"`，spec note＋ledger＋docstring 三處記錄）；聯合路徑自建
  bounded gather 承載 (close, entries, exits) 三元組。無新工具（工具總數不變）。
- **§2B 組合最佳化**（PyPortfolioOpt 逆向移植，spec `bawan.taalgo.portfolio-optimizer-reverse`）：
  新 extra `[portfolio-opt]`（pypfopt）＋`portfolio/optimizer.py` 薄封裝（max_sharpe／
  min_volatility／efficient_risk／HRP；HRP linkage 需 scipy shim）＋`service_optimizer.py`；
  工具 `portfolio_optimize`（缺席時零註冊＋警告契約照 backtest 前例）。工具總數 241→**242**。
- **§2C OHLCV 重取樣**（commit cb9ad0f）：`technical/resample.py`＋`resample_tools.py`：
  `technical_resample(symbol, freq="W"|"ME", start_date, end_date)` 日K→週線／月末線；
  空桶 drop、非法 freq ValueError。工具總數 242→**243**。

測試：全量 suite 3170 passed／221 deselected／1 xfailed；lint-imports 11 kept；
verify_citations 276/276。細節見 ledger。

---

## O. Phase 3 因子分析工具包（2026-12-18）

Phase 3（plan `2026-12-18-bawan-phase3-plan.md`，ledger `2026-12-18-bawan-phase3-ledger.md`）；
§3A 為第一段，源頭為 stefan-jansen/alphalens-reloaded（performance.py、utils.py）方法論逆向：

- **§3A 因子分析工具包**：新 domain `bawan/factor/`——`engine.py` 純計算（forward_returns／
  information_coefficient／quantile_returns／factor_decay／rank_autocorrelation；截面 Spearman 用
  rank+corrcoef；ic_std=0 → icir/t_stat=None；pairwise NaN 跳過）、`service.py`（FactorService：
  records→面板驗證、MAX_FACTOR_CELLS=50,000 DoS 防護、價格向 market_data PriceHistoryAdapter 取用、
  無價格 ticker 進 skipped_tickers）、`tools.py` 3 支——`factor_ic`／`factor_quantile_returns`／
  `factor_turnover`（皆唯讀；error payload 契約）。零 extra 依賴（純 pandas/numpy）、恆註冊。
  工具總數 243→**246**。測試：tests/factor/ 33 支（engine 手算 golden＋service fake seam＋tools 契約）；
  全量 suite 3203 passed。
- §3D cron 排程：見下節 P。
- §3C options BSM/IV：見下節 Q。

---

## P. Phase 3 後段：§3D cron 排程系統（2026-12-18）

spec `bawan.taalgo.scheduler`（confirmed）；源頭 maverick `platform.scheduler`（APScheduler
BackgroundScheduler）＋twsemcp 無對應（新建）。使用者裁示：最小可用（4 支工具）＋in-memory registry＋同步 task。

- **§3D 行程內 cron 排程**：核心 `bawan/platform/scheduler.py`（infra；JobRecord dataclass＋
  SchedulerService：register_task 白名單（內建 `noop`，同步 callable 限定）、add_job/remove_job/
  list_jobs/run_now/shutdown；misfire_grace_time=300、coalesce=True、max_instances=1；
  task 例外吸收進 last_error）；新 domain `bawan/scheduler/` 4 支工具——`scheduler_add_job`／
  `scheduler_list_jobs`／`scheduler_remove_job`／`scheduler_run_now`（選裝 extra `[scheduler]`：
  APScheduler>=3.11,<4；缺席時零註冊＋一行 warning，portfolio-opt/backtest 前例）。
  registry SOURCE_TAGS 加 `bawan.scheduler: frozenset()`（空 tag＝不讀外部資料源）。
  job registry 以 in-memory 為準（JSON 快照／程式重啟還原、AsyncIOScheduler 列為延伸項）。
  工具總數 246→**250**。測試：tests/platform/test_scheduler.py 14 支＋test_scheduler_tools.py 9 支；
  全量 suite 3226 passed。

---

## Q. Phase 3 後段：§3C 選擇權 IV/Greeks（Black-76）（2026-12-18）

spec `bawan.taalgo.options-iv-greeks`（confirmed）；源頭為 maverick `derivatives/taifex/options_analytics.py`
Black-Scholes/Black-76 方法論逆向＋dataprobe（`bawan/p2e-options-dataprobe.md`，FinMind 免費層可用）。
使用者六裁決（m15494）：純 numpy 不引 scipy（延緩 `[portfolio-opt]` 的 scipy 約束）。

- **§3C 選擇權 IV/Greeks**：新 domain `bawan/derivatives/options/`（巢狀於 derivatives，經
  `derivatives/__init__.py` 委派、inherits SOURCE_TAGS `taifex` 標籤，**不加新 SOURCE_TAGS/SOURCES**——
  比照 research FinMind 先例，`tests/contract/test_tool_registration.py` 封閉 11 來源斷言不變）：
  - `pricer.py` Black-76 純 numpy（norm_cdf/norm_pdf 用 math.erf、無 scipy）：`black76_price`
    （call/put 封閉式）＋`implied_volatility`（牛頓法＋二分保底、bracket [1e-6,10]、無解 raise ValueError）
    ＋`greeks`（delta/gamma/vega÷100/theta 年化，解析式）＋`time_to_expiry_years`（日曆日/365）。
  - `service.py` OptionsService（純計算、無 I/O、constructor 無引數）：implied_volatility/greeks/iv_surface；
    DEFAULT_RATE=0.0175（dataprobe 未決事項 #1 建議值、可覆蓋）；MAX_SURFACE_ROWS=5,000；iv_surface 逐列反解
    （settlement_price 優先、close 備援）＋summary（ATM call/put IV、均值、OI 加權、履約價區間），bad 列記 skipped。
  - `tools.py` 3 支——`options_implied_volatility`／`options_greeks`／`options_iv_surface`（皆唯讀、**純計算**
    吃呼叫端供給的報價列與標的期貨價；module-level `_service` seam＋configure＋_require_service；error payload
    契約；恆註冊、無 extra 依賴）。
  - Live-fetch wrapper `options_iv_surface_live`（`live_source.py` 為域 I/O 邊界；FinMind TXO 結算價＋
    TAIFEX 標的期貨價；F 三級降級鏈：顯式→TAIFEX 結算→put-call parity 中位數）已於 2026-12-18 落地
    （commit 49ab53d，live probe 2026-12-16 contract 202701、F=36914、solved 590）。
  - **§3C 週選契約支援（2026-12-19）**：`contract_month` token 由 YYYYMM 月選擴充為 `YYYYMMW#`（週選，
    第 # 個週三；W3 不存在＝與月選同日）、`YYYYMMF#`（週選，第 # 個週五）、群組 token `YYYYMMW`／`YYYYMMF`
    （該月全部週選系列）；dataprobe 實證 FinMind `contract_date` 含週選 token（2026-12-16：202612W4 n=600、
    202612W5 n=194、202612F3 n=864）。Token 驗證前移至 fetch 入口（非法 token 碰網路前即 ValueError）；
    parity 折現改逐 (strike, expiry) 分組（列自帶到期日優先）；TAIFEX 標的價一律以 YYYYMM 字首查詢
    （期貨為月選契約）；多系列時 provenance `expiry=null`＋`expiries` 串列。
  工具總數 250→253→**254**。測試：tests/derivatives/options/（pricer put-call parity＋IV round-trip＋Greeks 有限差分
  對比＋輸入驗證；service IV/surface/rate coercion；tools 註冊＋契約；live token 對映／群組過濾／折現分組）＋
  macro 註冊總數斷言 254；全量 suite **3338 passed**／221 deselected／1 xfailed。

---

## R. P1 路線：盤後分析四大功能（2026-12-24）

spec store nodes（已全數 confirmed）：`bawan.derivatives.payoff-tool`、`bawan.technical.pattern-tool`、
`bawan.briefing.post-market-tool`、`bawan.backtest.screener-bridge`（各含對應 `*.impl-1` impl-note）。
設計：`docs/design/2026-12-24-p1-roadmap-design.md`；計劃：`docs/superpowers/plans/2026-12-24-p1-roadmap.md`；
ledger：`docs/design/2026-12-24-p1-roadmap-ledger.md`。工具總數 267→**271**。

- **P1-1 `options_compute_payoffs` 期權組合到期損益**（commit a62b76d）：Black-76 純 numpy pricer（無 scipy），
  履約價損益表／最大回撤／損益兩平；`bawan/derivatives/options/` service＋tools。
- **P1-2 `technical_detect_patterns` K線型態偵測**（commit 793dbf9）：K線型態計數／偵測工具。
- **P1-3 `post_market_briefing` 盤後日報**（commit 0cf3527）：新 domain `bawan/briefing/` 六節編排
  （大盤指數、加權成交值、三大法人、波段提醒、自選股動態）；`registry.SOURCE_TAGS` 新條目
  `"bawan.briefing": frozenset({"twse","tpex","tdcc","mops"})`。
- **P1-4 `backtesting_from_screener` 選股×回測橋接**（commit 65a1654）：`bawan/backtest/service_screener_bridge.py`；
  import-linter 契約約束：bridge 得 import `bawan.screening.types`，tools.py 只 import 同域 bridge。
- 全量 gate：**3565 passed**／223 deselected／1 xfailed；ruff clean；lint-imports 13 kept／0 broken；
  verify_citations 9/9 verified。

---

## S. P2 路線：加值模型、警示、開放選股（2026-12-24）

spec store nodes（已全數 confirmed）：`bawan.market-data.river-chart-tool`、
`bawan.market-data.health-check-tool`、`bawan.portfolio.price-alert-tool`、
`bawan.screening.custom-catalog-tool`。設計：`docs/design/2026-12-24-p2-roadmap-design.md`；
計劃：`docs/superpowers/plans/2026-12-24-p2-roadmap.md`；ledger：`docs/design/2026-12-24-p2-roadmap-ledger.md`。
工具總數 271→**278**。

- **P2-8a `get_pe_river_chart` 本益比河流圖**（commit 53f8d98）：歷史 EPS 季度帶＋分位歷史 PER 乘上
  頻寬，繪出河流圖帶位；`bawan/market_data/` 新模組，PriceHistoryAdapter seam。
- **P2-8b `get_company_health_check` 財報健檢評分**（commit c3fd4d6）：純函式評分（同步 raise、
  工具殼轉 dict），多構面財報健康檢查。
- **P2-7a/7b 價格警示**（commits d11f749、9aa2a6a）：`pf_price_alert_rules` 表（五類
  condition_type：price_above/price_below/change_pct_above/change_pct_below/volume_spike）＋
  規則管理工具＋`price_alert_check` 掃描（`bawan/portfolio/alerts.py` scan_price_alerts、
  scheduler 共享單例 `get_scheduler_service()`、PriceHistoryAdapter seam）。
  偏離設計稿兩處（使用者已核准，m02354）：警示 universe 以既有持倉＋watchlist 規則即
  universe；scheduler 共享單例 wiring。
- **P2-9a/9b 開放條件選股**（commits 495a01e、3d07f7c）：`bawan/screening/custom_catalog.py`
  20 欄目錄（技術面 13＋估値 3＋籌碼 4）×六運運算元（<、<=、>、>=、==、between）×一層
  all/any；`screening_run_custom` 工具三來源 wiring（技術面全重算、估値 market_snapshot、
  籌碼 t86_flows；best-effort 缺值記 data_notes；universe 上限截斷）。
  紅線：不改既有 screens.py／ScreeningCriteria／ScreenName／scr_results；不合併 value_tools（§E 裁示）。

**邊界記錄（裁示，零工量）**：

- **P2-6 分點/分支籌碼**：close as known boundary — 主檔工具已現成，重開＝願付費買源
  （`docs/design/2026-12-24-p2-discussion-notes.md` P2-6）。
- **P2-10 全球行情**：維持 FEATURE-MAP A8 不採用；重開＝使用者明確表態（discussion-notes P2-10）。

---

## 彙總：bawan 建議構成

| 層 | 來源 | 說明 |
|----|------|------|
| 核心資料層＋衍生品＋籌碼面＋TW 特有工具 | **twsemcp 全部 272 支**（扣除 I7/I8 開發工具類） | 優先參照物件，規格直接沿用 |
| 技術分析補強 | maverick `technical.indicators.adx/atr`＋`technical.analysis.*`＋`technical.service/tools` | ADX、ATR、Stochastic 與 D 類不重疊部分；Phase 1a 已以 TA-Lib extra 落地（239→241 支，見 M 節） |
| 回測/策略 | maverick `backtesting.*` **F1–F9 全部**（含 ML 策略群） | 需 TW 資料適配層（接點：`service.fetch-frame`） |
| 組合/日記/風控 | maverick `portfolio.*` G1–G6 | G4 regime 基準 SPY→TAIEX 適配 |
| 儲存基礎 | maverick `platform.db.*`＋`platform.cache.*` | 支撐回測與日記 |
| MCP 骨架 | twsemcp `toolkit.*`＋`server.health`＋`utils.http-transport/circuit-breaker/deadline` | 優先；maverick `assembly.build-server` 模式參考 |

## 決策記錄（2026-12-12，使用者確認）

| # | 議題 | 決策 |
|---|------|------|
| 1 | F9 ML 策略群 | **F1–F8 與 F9 ML 全部收**（adaptive/ensemble/online-learning/regime-aware/feature-engineering/ml-predictor＋tools-ml） |
| 2 | H 研究/sentiment/綜合報告 | **先網路調查臺股專屬來源**（已完成，見 H 節）：搜尋/新聞✅找到→採用 FinMind＋TWSE 官方；sentiment/綜合報告無外部來源→**批准自建**（見 #7）。**2026-12-15 修訂**：SearXNG 保留（也能搜尋新聞），FinMind/Anue 為新增來源而非取代；Exa 維持取消。 |
| 3 | E 選股篩選 | **兩套並行**：twsemcp 估值篩選＋maverick rubric 動能篩選；export 給 LLM 的介面**拆成兩支獨立 API** |
| 4 | I7 evals | **bawan 自帶**；介面由本企劃先定義 |
| 5 | ticker/符號 | **沿用 twsemcp 原有設計**（5 位股票代號＋既有期貨/選擇權契約格式） |
| 6 | id 字首 | **`bawan.*`**（banwan 確認為筆誤，2026-12-12 二次確認）；**MCP tool 字首 `bw_`** |
| 7 | H2 sentiment / H3 綜合報告 | **批准自建方案**（2026-12-12）：H2 = 用自家 TAIFEX/TWSE/TPEx 資料計算臺股情緒指數（百分位/Z-score）＋ LLM 新聞情緒分析；H3 = LLM 從 MOPS 重大訊息＋財報＋H1 新聞＋法說會資料合成綜合報告；皆不依賴外部來源 |
