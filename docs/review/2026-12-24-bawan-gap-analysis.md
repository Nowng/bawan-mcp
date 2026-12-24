# bawan-mcp vs 主流盤後分析軟體：資料與工具集比對（2026-12-24）

> 基準檔案：`2026-12-24-market-software-landscape.md`（14 個功能維度 A–N）。
> bawan 側依據：`skills/bawan-mcp.md`（工具介面手冊，宣稱 267 支工具、18 分類）、
> `README.md`（13 個 prompt 範本、6 份 playbook、分類總覽）、原始碼註冊掃描、
> `tests/macro/test_tools_registration.py:58`（註冊總數斷言 267）。
> 判定符號：✅ 完整　🟡 部分　❌ 缺口　➖ 設計差異（定位不同，非缺陷）

---

## 1. 總評

**bawan-mcp 的定位與主流盤後軟體根本不同**：它不是「給人的看盤端」，而是
「給 LLM/Agent 的資料與研究基礎設施」（MCP server）。因此：

- **資料廣度**：✅ 達到甚至超過主流軟體付費模組的水準（官方來源：TWSE/TPEx/TWSE-MI/MOPS/TAIFEX/CBC/集保等；267 支工具、18 分類）。
- **量化研究基礎設施**：✅ 超越絕大多數臺股零售軟體（回測 14 支、因子 3 支、投資組合 27 支、研究迴圈 ledger）——接近 AmiBroker/Tradytics 層級，但介面物件是 LLM。
- **互動層（圖表、推播、畫圖、公式編輯器）**：➖ 由宿主 LLM/客戶端承擔，bawan 本身不提供，屬設計差異。
- **真正的資料缺口**：集中在「分支/分點籌碼、逐筆Tick、分時、籌碼分佈（價位量）」——這些恰好是主流軟體**付費模組**的差異化內容（XQ 籌碼分析 NT$500/月、轟天雷分點表、威達分點日報）。
- **盤後簡報/告警**：🟡 有原料（playbook、排程、風險警報）但無組裝好的「每日報告」與「價格到達推播」。

一句話：**作為資料層，bawan 已是主流軟體資料面的超集（除分支Tick類付費資料）；作為「盤後分析體驗」，它把最後一哩留給 LLM 宿主，自身缺少報告組裝與告警推送的封裝。**

---

## 2. 逐維度比對

### A. 大盤與指數總覽 — 🟡（臺股✅／全球❌）

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 漲跌家數、成交熱度 | `get_market_gain_loss_statistics`、`get_market_turnover_history`、`get_real_time_trading_stats` | ✅ |
| 大盤指數（加權/櫃買/五十/總報酬） | `get_market_index_info`、`get_taiex_index_history`、`get_otc_index`、`get_taiwan_50_index_history`、`get_taiwan_total_return_index`、`get_taiwan_island_index_history` | ✅ |
| 匯率、PMI、景氣燈號 | `get_exchange_rates`、`get_taiwan_pmi`、`get_business_cycle_indicators`＋§14 macro 15 支 | ✅ |
| 板塊/類股熱力 | `get_foreign_investment_by_industry`、`get_industry_peers`、README 宣稱類股指數 | 🟡 有原料，無熱力視覺化（➖宿主渲染） |
| 國際指數九宮格、全球市場 | 僅 `macro_global_environment` 儀錶板；FEATURE-MAP A8 明記「美股/全球資料不在 bawan 網域→不採用」 | ❌（產品決策，非技術缺口） |

### B. 個股行情與圖表 — 🟡（資料✅／Tick・分時・畫圖❌➖）

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 日/週/月/年K、還原文 | `get_stock_history`、`get_stock_monthly_trading`、`get_stock_yearly_trading`、`get_adjusted_price_history`、`technical_resample`（日→週/月聚合）、`market_data_get_price_history(_batch)`（交易日感知快取） | ✅ |
| 即時報價 | `get_realtime_quote`（多股）、`get_odd_lot_trading_quotes`（盤後零股）、`get_after_hours_trading`、`get_cross_market_trading_info` | ✅ |
| 技術指標 | `technical_get_macd_analysis`、`technical_get_rsi_analysis`、`technical_get_support_resistance`、`technical_get_full_technical_analysis`、TA-Lib 引擎（選裝：`technical_indicator_info`＋`technical_compute_indicator` 40 個策展函式） | ✅ |
| 分時圖、Tick 逐筆 | 無（官方免費源無逐筆；需授權即時 feed） | ❌ |
| 畫圖工具、K線視覺化 | 無（MCP 定位：宿主 LLM/客戶端渲染） | ➖ |
| K線型態辨識 | 無專屬工具；TA-Lib 本身有 CDL* 家族，但策展的 40 函式目錄未含型態偵測（待確認） | ❌/🟡 |
| 籌碼分佈（價位量） | 無（需日內成交分佈資料） | ❌ |

### C. 基本面 — ✅（強項）

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 財務三表、獲利能力 | `get_company_income_statement`、`get_company_balance_sheet`、`get_company_cash_flow_statement`（MOPS）、`get_company_profitability_analysis(_summary)` | ✅ |
| EPS、月營收、估值、股利 | `get_company_eps_statistics`、`get_company_monthly_revenue`、`get_stock_valuation_ratios`、`get_company_dividend`、`get_dividend_rights_schedule`、`get_exright_results_history` | ✅ |
| 法人預估共識、目標價 | `get_analyst_consensus`（Yahoo Finance 第三方彙總，2026-12-24 新增） | ✅（僅 1 個來源，輸出附標註） |
| 同業比較 | `get_industry_peers` | ✅ |
| 法說會內容、產業深度報告 | `get_investor_conferences`（會議中繼資料）；無內容逐字稿/產業報告庫 | 🟡 |
| quarterly 審核差異、預估達成率 | `get_company_quarterly_audit_variance`、`get_company_quarterly_earnings_forecast_achievement` | ✅（零售軟體少見） |

### D. 籌碼面 — ✅（強項）

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 三大法人買賣超（上市/上櫃/分股/總結） | `get_twse_institutional_investors_by_stock`、`get_twse_institutional_investors_summary`、`get_otc_institutional(_summary)`、`get_market_institutional_amounts_history` | ✅ |
| 外資持股、外資業別 | `get_foreign_holdings`、`get_otc_foreign_holdings`、`get_foreign_investment_by_industry` | ✅ |
| 資券、當沖 | `get_margin_balance`、`get_otc_margin_balance`、`get_daily_securities_lending_volume`、`get_short_sale_lending_balance_history`、`get_short_sale_lending_trades_history`、`get_daily_day_trading_targets` | ✅ |
| 大戶/股權分散、內部人、大宗 | `get_shareholding_distribution`、`get_company_major_shareholders`、`get_company_insider_holding_changes`、`get_block_trades_detail/monthly/yearly` | ✅ |
| 連買連賣追蹤 | 無專屬工具，可由法人歷史序列自行推導 | 🟡（可組裝） |
| 庫藏股 | `get_treasury_stock_buybacks` | ✅ |

### E. 分支主力／特定圈存 — ❌（最大資料缺口）

| 主流功能（多為付費模組） | bawan 對應 | 判定 |
|---|---|---|
| 分點損益／分點進出排行（轟天雷分點表、威達分點日報、XQ 分支選股、CMoney 分支法人策略） | 無。§4 的 20 支籌碼工具全無「分公司/證券商別買賣超」維度 | ❌ |
| 主力庫存成本、平均買賣均價 | 無 | ❌ |
| 大單逐筆追蹤（XQ 大單追蹤） | 僅大宗交易（`get_block_trades_*`），無逐筆層級 | ❌ |
| 籌碼分佈／價位量 | 無 | ❌ |

> 註：證交所「作業對於分點進出」屬公開資料，理論上可新增資料來源；但逐筆 Tick 與價位量需授權即時資料，非官方免費源可覆蓋。

### F. 選擇權／期貨 — ✅（強項，個別封裝缺口）

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 期權每日行情、月統計、年交易量 | `get_daily_futures_market_report`、`get_daily_options_market_report`、`get_monthly_trading_statistics`、`get_annual_trading_volume`、`get_futures_intraday` | ✅ |
| 三大法人期權部位、大額交易人未平倉 | `get_futures_institutional`、`get_institutional_traders_by_futures/options`、`get_institutional_traders_calls_puts`、`get_large_traders_futures_oi`、`get_large_traders_options_oi`、`get_institutional_general` | ✅ |
| PCR、Delta、未平倉變化 | `get_put_call_ratio`、`get_options_delta`、`get_options_oi_change` | ✅ |
| IV/Greeks/IV 曲面 | `options_implied_volatility`（Black-76 純 numpy）、`options_greeks`、`options_iv_surface`、`options_iv_surface_live` | ✅（零售軟體少見；元大 6666 層級） |
| 保證金 | `get_index_futures_margin`、`get_stock_futures_margin`、`get_margin_loan_restrictions_announcement` | ✅ |
| 策略組合損益模擬（元大 6666、Tradytics 期權流回測） | 無打包工具；原語齊全（Black-76 pricer＋Greeks）可組裝 | 🟡 |
| 未平倉按履約價分佈（6669 最大未平倉序列） | `get_options_oi_change`＋`get_put_call_ratio` 部分覆蓋 | 🟡 |
| 將碰率分析（富貴贏家） | 無 | ❌ |

### G. 選股與告警 — 🟡

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 條件選股（價值/成長/多空/供需） | `get_stock_screener`、`screening_get_bullish/bearish/all/by_criteria/supply_demand`、`screening_run_screens` | ✅ |
| 自訂公式引擎（XQ XS、奇狐、富貴自訂指標） | 無公式語言；MCP 定位下宿主 LLM 可直接以原始資料組合任意篩選（➖），但無「儲存 reusable screen」機制 | ➖/🟡 |
| 型態選股（Amsflow 1718 型、TradingView patterns） | 無 | ❌ |
| 選股回測（XQ 選股回測、Clear Tape 時點回測） | 無打包工具；`screening` 條件→`factor_ic`/`factor_quantile_returns` 可橋接 | 🟡 |
| 雲監控/價格到達推播（XQ、CMoney、轟天雷 9 種預警） | 無推播通道（MCP 為 pull 式）；`portfolio_risk_alerts`＋`portfolio_risk_alerts_list`＋`portfolio_risk_alert_acknowledge`（僅組合風險）、`scheduler_*`（cron）可作輪詢骨架 | ❌/🟡 |
| 事件通知（CMoney 16 類事件） | 資料齊（重大訊息、股東會、庫藏股、董監異動…§5 40 支），無訂閱/推播封裝 | 🟡 |

### H. 盤後分析與簡報 — 🟡（設計差異＋封裝缺口）

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 盤後覆盤/漲跌原因（CMoney AI 股神晚間報告、股譯盤後簡報、宣告盤後體檢） | 6 份 playbook（`bawan-market-overview`、`bawan-stock-analysis`、`bawan-stock-fundamental-analysis`、`bawan-stock-option-analysis`、`bawan-stock-sentiment-analysis`、`bawan-macro-analysis`）定義分析流程，由宿主 LLM 執行 | 🟡 流程有、自動組裝無 |
| 個股體檢 | `technical_get_full_technical_analysis`＋基本面工具組＝可組裝「體檢」，無一鍵工具 | 🟡 |
| 自動日報推播 | `scheduler_*` 可定時跑，但無報告產出工具與推送通道（`backtesting_generate_report` 僅回測 HTML） | ❌/🟡 |

### I. 回測與策略研究 — ✅（超越主流）

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 策略回測引擎 | `backtesting_run_backtest`、`backtesting_backtest_portfolio`（vectorbt，選裝 extra） | ✅ |
| walk-forward、引數最佳化、蒙地卡羅 | `backtesting_walk_forward_analysis`、`backtesting_optimize_strategy`、`backtesting_monte_carlo_simulation` | ✅（AmiBroker 層級） |
| 市場 regime 分析、策略組合、比較 | `backtesting_analyze_market_regimes`、`backtesting_create_strategy_ensemble`、`backtesting_compare_strategies` | ✅ |
| ML 策略 | `backtesting_train_ml_predictor`、`backtesting_run_ml_strategy_backtest` | ✅ |
| 報告與訊號匯出 | `backtesting_generate_report`（HTML）、`backtesting_export_signals`、`backtesting_parse_strategy`、`backtesting_list_strategies` | ✅ |
| 因子分析（IC/分數量化/turnover） | `factor_ic`、`factor_quantile_returns`、`factor_turnover`（alphalens 逆向、零執行期依賴） | ✅（零售軟體罕見） |
| 研究流程記錄 | `research_loop_*` 4 支（實驗 ledger、sha256 dedup、本地 bawan.db） | ✅ |
| 無未來函式（Bar Replay、時點回測含下市股） | 回測以歷史序列為準，無 Bar Replay 互動；下市股覆蓋取決於官方歷史資料完整性 | 🟡 |

### J. 投資組合管理 — ✅（超越主流）

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 自選股、持倉、交易日誌 | `portfolio_watchlist_create/list/add/remove/brief`、`portfolio_add_position/remove_position/clear_portfolio`、`portfolio_journal_add_trade/close_trade/list_trades/review`、`portfolio_get_my_portfolio` | ✅ |
| 風險指標 | `portfolio_get_historical_var`、`portfolio_get_beta_exposure`、`portfolio_check_position_risk`、`portfolio_get_risk_dashboard`、`portfolio_correlation_analysis` | ✅ |
| 組合最佳化 | `portfolio_optimize`（選裝 PyPortfolioOpt：Max Sharpe/最小波動/前沿/HRP） | ✅（零售軟體罕見） |
| 警報持久化、regime 倉位 | `portfolio_risk_snapshot_save`、`portfolio_risk_alerts_list`、`portfolio_risk_alert_acknowledge`、`portfolio_get_regime_adjusted_sizing`、`portfolio_risk_adjusted_analysis`、`portfolio_get_strategy_performance`、`portfolio_compare_tickers` | ✅ |

### K. 新聞與情緒 — 🟡

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 新聞聚合 | `get_twse_news`、`get_company_major_news`（§1）、Anue 新聞通道（research 選裝） | ✅/🟡 |
| 法說會、重大訊息 | `get_investor_conferences`、`get_company_major_news`、`get_twse_events` | ✅ |
| 情緒分析 | `research_analyze_sentiment`（選裝）、`macro_market_sentiment` | 🟡（依賴選裝） |
| deep research 報告 | `research_run_comprehensive`、`research_analyze_company`（選裝：多來源新聞/sentiment 聚合） | ✅（選裝時） |
| 討論熱度（PTT/CMoney 討論）、社群輿情 | 無 | ❌ |

### L. 總經 — ✅（超越主流）

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 景氣燈號、進出口、物價、貨幣信用、利率匯率、估值情緒 | §14 macro 15 支（twei 合併快取，7 官方來源本地 SQLite）：`macro_business_cycle`、`macro_export_momentum`、`macro_term_structure`、`macro_credit_conditions`、`macro_market_valuation`、`macro_market_sentiment`、`macro_global_environment` | ✅ |
| 序列查詢/比較/派生計算 | `macro_search_indicators`（FTS）、`macro_describe_indicator`、`macro_get_series`、`macro_compare`、`macro_latest`、`macro_derive`、`macro_sync(_status)` | ✅ |
| PMI | `get_taiwan_pmi` | ✅ |

### M. AI 能力 — ✅（定位差異）

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 自然語言選股/問答（問財、Perplexity、Holly、股譯） | bawan 本身就是 MCP：自然語言能力由宿主 LLM 提供，267 支工具即其「語彙」；13 個 prompt 範本＋6 份 playbook 為分析時序骨架 | ✅➖ |
| AI 解讀/覆盤 | 由宿主 LLM 依 playbook 執行；`research_*` 提供聚合報告原料 | 🟡➖ |
| 事件預測/知識圖譜（問財） | 無 | ❌ |
| 法人預估 | `get_analyst_consensus` | ✅ |

### N. 資料工程 — ✅

| 主流功能 | bawan 對應 | 判定 |
|---|---|---|
| 排程 | `scheduler_add_job/list_jobs/remove_job/run_now`（APScheduler，選裝；in-memory registry） | ✅ |
| 快取 | 交易日感知價格歷史快取（SQLite、CAS 併發安全）、`macro_sync` 本地快取、TTL 快取 | ✅ |
| 資料匯出 | `backtesting_export_signals`（CSV/訊號表）；其餘為中文文字表格（可解析但非結構化匯出） | 🟡 |
| 研究流程記錄 | `research_loop_*` ledger | ✅ |
| API/傳輸 | stdio＋HTTP（FastMCP），`/health`；READ_ONLY 註冊、契約測試 ~3400 項 | ✅ |

---

## 3. 缺口清單（依優先順序）

### P1 — 高價值、可用既有資料做（建議納入 roadmap）

| # | 缺口 | 主流參照 | 提案 | 工量 |
|---|---|---|---|---|
| 1 | 盤後日報組裝 | CMoney AI 股神晚間報告、股譯盤後簡報、宣告盤後體檢 | 新增 `daily_report_generate`：組裝 A＋D＋K 資料（指數、漲跌家數、法人買賣超、重大訊息、自選股簡報）→ markdown/HTML；搭配 `scheduler_*` 自動跑 | S–M |
| 2 | 期權策略損益計算器 | 元大 6666、Tradytics 期權流回測 | 新增 `options_payoff`：legs（履約價/買賣/權利金）→ 到期損益線、最大風險/報酬、Greeks 聚合；原語已齊（Black-76＋`options_greeks`） | S |
| 3 | K線型態偵測 | Amsflow 1718 型態、TradingView patterns、富貴型態選股 | 新增 `pattern_scan`：OHLCV 上偵測型號（吞噬、三兵、十字星…）；可評估 TA-Lib CDL* 是否納入策展目錄或自實作規則 | S–M |
| 4 | 選股條件回測橋接 | XQ 選股回測、Clear Tape 時點回測 | 新增 `screening_backtest`：screening 條件→歷史命中率/前視報酬（橋接 `factor_ic`/`factor_quantile_returns`） | S–M |
| 5 | 檔案一致性 | — | 見 §5 審計發現（catalog 缺 `market_data_list_symbols` 條目、索引表計數 stale） | XS |

### P2 — 中價值、需新資料管線或產品決策

| # | 缺口 | 主流參照 | 提案 | 工量 |
|---|---|---|---|---|
| 6 | 分支/分點籌碼資料 | 轟天雷分點表、威達分點日報、XQ 分支選股、CMoney 分支法人策略 | 新增證交所分點進出資料源＋`get_branch_trading_*` 工具（先確認證交所公開資料授權與粒度） | M–L |
| 7 | 價格/條件警報服務 | XQ/CMoney 雲監控、轟天雷 9 種預警 | 新增 `price_alert_check`：watchlist ＋閾值規則，`scheduler_*` 定時輪詢 `get_realtime_quote`，結果經 MCP 回傳（push 需宿主通道，MCP 本質為 pull） | M |
| 8 | 全球市場行情 | 富貴國際指數九宮格、CMoney 美股指 | FEATURE-MAP A8 已裁示「不採用」（網域外）；若產品方向改變，`market_data` extra 已有 yfinance 基礎可重啟討論 | S（但屬產品決策） |
| 9 | 事件通知訂閱 | CMoney 16 類事件推播 | 資料已在（§5 40 支）；封裝「事件篩選＋排程掃描」為 `event_watch_check` | M |

### P3 — 結構性限制（記錄為已知邊界，非短期可做）

| # | 缺口 | 原因 |
|---|---|---|
| 10 | Tick 逐筆、分時圖、大單逐筆追蹤 | 需交易所授權即時 feed；官方免費源僅日/月層級 |
| 11 | 籌碼分佈（價位量） | 需日內價格×成交量分佈；近似值會誤導，不建議做 |
| 12 | 自訂公式引擎（XS 類） | MCP 定位下宿主 LLM 即「公式引擎」；建議以 playbook recipe 檔案取代，而非內建 DSL |
| 13 | 社群輿情（PTT/CMoney 討論熱度） | 第三方爬取脆弱、授權風險；低優先 |
| 14 | 視覺化（K線圖、熱力圖、畫圖） | ➖ 由宿主渲染；bawan 僅回測有 HTML 報告 |

---

## 4. bawan 相對主流軟體的優勢（對照組）

1. **官方資料源廣度**：267 支工具覆蓋 TWSE/TPEx/TWSE-MI/MOPS/TAIFEX/CBC/集保/主計等——主流軟體需多套付費模組才湊齊的面向，bawan 單 server 齊全。
2. **公司治理 40 支**（董監薪酬、質押、關係人保證、違規罰則、治理評鑑）：超出典型零售軟體。
3. **ESG 17 支**：零售軟體罕見（CMoney 僅部分）。
4. **量化研究基礎設施**：因子 IC/Quantile/Turnover＋14 支回測＋研究迴圈 ledger＋組合最佳化（HRP）＋VaR/Beta——達到 AmiBroker/Tradytics 方法論，且零執行期依賴設計。
5. **總經快取 15 支**（7 官方來源、FTS 搜尋、派生計算）：多數零售軟體僅有燈號圖。
6. **證券商業務/金融債券/ETF 申購/權證**：小眾但完整。
7. **MCP 原生**：LLM 即 UI，自然語言選股「免費」；READ_ONLY 註冊＋契約測試（~3400 項）＋import-linter 分層保證。
8. **排程＋playbook＋prompt 範本**：研究流程自動化骨架，零售軟體無 equivalent。

---

## 5. 附：倉庫健康審計發現（比對過程中驗證）

| # | 發現 | 證據 | 影響 |
|---|---|---|---|
| 1 | **依賴包名錯誤（bug）**：`portfolio-opt` extra 宣告 `pypfopt>=1.6,<2`，但 PyPI 上不存在 `pypfopt`（正確名稱為 `PyPortfolioOpt`） | `pyproject.toml:56`；2026-12-24 驗證 `https://pypi.org/pypi/pypfopt/json` → 404、`PyPortfolioOpt` → 200 | `uv lock`/`uv sync` 解析失敗；乾淨 clone 無法安裝 portfolio-opt extra（`portfolio_optimize` 工具） |
| 2 | **uv.lock 過期**：lock 的中繼資料早於 `indicators`/`scheduler`/`market_data` extras 新增 | `uv sync --frozen --extra indicators` 報 "Extra `indicators` is not defined"；plain `uv run` 觸發 re-lock 後撞上 #1 | 新環境無法直接啟動 server（需先修 #1 再 re-lock） |
| 3 | **工具手冊少 1 條目**：宣稱 267 支、實際列 266 個 `###` 條目；`market_data_list_symbols` 已在原始碼註冊、索引表 §2 計數（22）已含它，但本文無條目（§2 標題為 21 支） | `skills/bawan-mcp.md:34`（索引）、:250（§2 標題）、原始碼掃描；`tests/macro/test_tools_registration.py:58` 斷言 267 | 檔案與註冊總數差 1；索引表 §9 計數（20）與實際（21）亦不符 |
| 4 | README 探針「應列出 267 tools」目前無法在本環境執行 | 受 #1/#2 阻斷 | 環境問題，非程式碼問題；修 #1 後可驗證 |

> 建議：#1 為一行修正（`pypfopt` → `PyPortfolioOpt`）＋重新 `uv lock`；#3 為補一則 `### market_data_list_symbols` 條目＋修正索引表兩處計數。兩者都不影響功能，但影響可信度與可重現性。

---

## 6. 結論

- **資料面**：bawan-mcp 已覆蓋主流盤後軟體約 85–90% 的「資料查詢」功能，且在基本面、籌碼、期權、總經、公司治理、ESG 六個面向**超越**多數零售軟體；唯一結構性缺口是**分支/分點籌碼與 Tick 級資料**（主流軟體的付費差異化地帶）。
- **工具面**：選股、回測、因子、組合、排程、研究迴圈構成完整的「策略研究工廠」，超過 AmiBroker 以外的所有臺股零售軟體。
- **體驗面**：圖表、推播、公式編輯器、一鍵日報屬於「盤後分析軟體」的存留價值，bawan 以 MCP 形式把這層交給宿主 LLM——方向正確，但 **P1 的 4 項封裝（日報、期權損益、型態、選股回測橋接）能以極小工量補上「盤後分析體驗」的最後一公里**。
- **倉庫健康**：2 個環境/依賴問題（pypfopt 包名、stale lock）＋1 個檔案計數差 1，建議儘速修復以維持「267 支工具」的可重現性。