# bawan MCP 工具介面手冊

bawan 是臺股股市 MCP 伺服器，提供 **278 支**工具，涵蓋行情、財報、籌碼、期權、ESG、選股、技術分析、總經資料、投資組合、回測、因子分析、排程與法人預估共識。本檔案是**唯一的工具介面手冊**：每支工具的分類、引數與型別以本檔案為準。

## 如何使用本檔案

1. 由下方「工具分類索引」找到主題，或直接按工具名搜尋 `### ` 標題。
2. 每支工具的條目格式：名稱 → 一句話功能 → 引數清單（型別、必填／預設值、說明）。
3. **分析流程與呼叫時序**見六份 playbooks（本手冊只講「怎麼呼叫」，不講「怎麼分析」）：
   - `bawan-market-overview.md` — 大盤分析
   - `bawan-stock-analysis.md` — 個股技術面分析
   - `bawan-stock-fundamental-analysis.md` — 個股基本面分析
   - `bawan-stock-option-analysis.md` — 選擇權與期貨分析
   - `bawan-stock-sentiment-analysis.md` — 個股情緒分析
   - `bawan-macro-analysis.md` — 總體經濟分析（twei 合併快取）

## 引數慣例（所有工具通用）

- **日期格式**：西元 `YYYYMMDD`（8 碼、無連字號），例如 `"20260610"`。月度類引數（月營收、還原價格、月統計）用 `YYYYMM`。**例外**：§14 總經工具（twei 快取）的日期一律 `YYYY-MM-DD`（帶連字號），例如 `"2026-01-01"`。
- **留空的含義**：多數工具日期留空＝「最新交易日」或「最近 N 天／本月」，各工具的條目會註明；不確定時先留空呼叫一次看回傳。
- **股票代號**：4 碼數字字串，例如 `"2330"`（臺積電）、`"0050"`（ETF）。上櫃、興櫃代號格式相同。
- **上市 vs 上櫃**：工具名帶 `otc_` 字首查**上櫃**（櫃買中心），不動查**上市**（證交所）。全市場資料需要兩邊各呼叫一次再合併。
- **必填引數**標記為（必填）；有預設值的標記為（預設 X）；未標記且無預設＝選填字串（留空即不篩選）。
- **分頁**：全市場類工具多有 `limit`（預設 30～50）與 `offset`；要全部資料請自帶分頁迴圈或加篩選條件。
- **區間上限**（超過會報錯或截斷）：期權每日行情 ≤ 1 個月；三大法人期權 ≤ 92 天；大額交易人 ≤ 1 個月；匯率 ≤ 120 個交易日；日K視窗類以單月為單位。
- **回傳格式**：絕大多數回傳**中文文字表格**（含標題列、單位、合計行），不是 JSON；「查無契約／查無資料」訊息代表該日無資料，不是錯誤。
- `research_` 字首的 3 支工具為選裝元件，未安裝時呼叫會報錯，先確認伺服器回應。

## 工具分類索引

| # | 分類 | 支數 | 內容 |
|---|------|-----|------|
| 1 | 指數與市場總覽 | 15 | 大盤指數、成交熱絡度、總經（匯率、PMI）、景氣燈號 |
| 2 | 個股行情與交易 | 23 | 日行情、日K/月K/年K、即時報價、盤後零股、上櫃行情、交易標的清單 `market_data_list_symbols`、交易日感知價格歷史快取、本益比河流圖 `get_pe_river_chart` |
| 3 | 風險標示與交易限制 | 13 | 注意股、處置股、暫停交易、當沖限制（交易前風掃） |
| 4 | 籌碼面與法人動向 | 20 | 三大法人買賣超、股權分散、券資轉、內部人、大宗交易 |
| 5 | 公司資料與治理 | 40 | 公司概況、董監事、股東會、治理、違規罰則、重大訊息 |
| 6 | 財務、估值與股利 | 15 | 財報三表、獲利能力、EPS、月營收、股利、估值、同業、財報健檢 `get_company_health_check` |
| 7 | ESG 與企業社會責任 | 17 | 氣候、能源、水廢、供應鏈、CSR |
| 8 | ETF、權證與證券商 | 19 | ETF 淨值申購、權證、證券商業務、金融債券 |
| 9 | 期貨與選擇權 | 22 | 期權每日行情、法人期權動向、未平倉、PCR、Delta、保證金、IV/Greeks、組合損益 |
| 10 | 選股與技術分析 | 17 | 選股器（看多/看空/自訂）、開放條件選股 `screening_run_custom`、MACD、RSI、支撐壓力、K 線型態偵測 `technical_detect_patterns`、TA-Lib 指標引擎（選裝 extra）、多時間框架聚合 `technical_resample` |
| 11 | 投資組合管理 | 31 | `portfolio_` 字首：持倉、損益、再平衡、組合最佳化 `portfolio_optimize`（選裝 extra）、風險持久化（快照/警報歷史/確認）、風險指標（Historical VaR、Beta 暴露度）、價格警示規則管理 `portfolio_price_alert_*`、一次性掃描 `price_alert_check` |
| 12 | 回測引擎 | 15 | `backtesting_` 字首：策略回測與績效、HTML 圖表報告 `backtesting_generate_report`、訊號表匯出 `backtesting_export_signals`、選股×回測橋接 `backtesting_from_screener` |
| 13 | 研究報告（選裝） | 3 | `research_` 字首：新聞與研究報告 |
| 14 | 總經資料（twei 合併快取） | 15 | 7 官方來源本地 SQLite 快取：景氣燈號、進出口、物價、貨幣信用、利率匯率、估值情緒 |
| 15 | 因子分析 | 3 | `factor_` 字首：因子 IC、分數量化報酬、turnover（alphalens 逆向移植、零執行期依賴） |
| 16 | 排程 | 4 | `scheduler_` 字首：行程內 cron 排程（APScheduler，選裝 extra）：add/list/remove/run_now |
| 17 | 研究迴圈 | 4 | `research_loop_` 字首：實驗 ledger（建案/列表/狀態推進/發現記錄；sha256 簽名 dedup、寫入本地 bawan.db） |
| 18 | 法人預估共識 | 1 | `get_analyst_consensus`：分析師目標價、評等分佈、分期 EPS 預估（Yahoo Finance 第三方彙總，非官方交換資料，僅供參考） |
| 19 | 盤後日報編排 | 1 | `post_market_briefing`：一次組裝六節盤後快報（指數／三大法人／券資轉／大宗／重大訊息／注意股），單節失敗隔離、頂層恆 success |

## 常用操作範例

以下為單一工具的直接呼叫範例（引數值為示例）；多工具組成的分析流程見各 playbook。

```text
單股今日行情與成交量
  get_stock_daily_trading(stock_no="2330")

近一個月亮日K（stock_no 與 date 都必填，date＝視窗基準日）
  get_stock_history(stock_no="2330", date="20261216")

長期趨勢（還原權息日K，比較長期報酬必用）
  get_adjusted_price_history(code="2330", start_month="202501", end_month="202612")

盤中即時報價（可一次多支）
  get_realtime_quote(stock_nos=["2330", "2317", "2454"])

大盤總覽（指數收盤＋全市場漲跌家數）
  get_market_index_info(category="major")
  get_market_gain_loss_statistics()

加權指數本月每日開高低收
  get_taiex_index_history()

財報三表（體檢起點）
  get_company_income_statement(code="2330")
  get_company_balance_sheet(code="2330")
  get_company_cash_flow_statement(code="2330")

月營收趨勢（比財報早約 10 天公佈）
  get_company_monthly_revenue(code="2330", start_month="202601")

外資持股比率變化（個股）
  get_foreign_holdings(stock_no="2330")

融資融券水位（個股）
  get_margin_balance(stock_no="2330")

期貨行情總覽（TX＝臺指期；填股票代號＝該股股票期貨）
  get_daily_futures_market_report(contract="TX")
  get_daily_futures_market_report(contract="2330")

選擇權市場情緒（臺指選擇權 PCR，預設近 30 天）
  get_put_call_ratio()
  get_large_traders_options_oi(contract="TXO")

單股完整技術掃描（趨勢＋所有指標）
  technical_get_full_technical_analysis(ticker="2330")

選股器（最新看多動能快照）
  screening_get_bullish(limit=20)

估值與同業對比
  get_stock_valuation_ratios(stock_no="2330")
  get_industry_peers(code="2330")

股利政策（配息穩定性）
  get_company_dividend(code="2330")

交易前風險掃描（處置／注意／暫停）
  get_market_disposal_stocks()
  get_today_notice_stocks()
  get_suspended_trading_stocks()

ETF 淨申購與折溢價（規模排序）
  get_etf_daily_nav(limit=30)
```

## 易混淆工具對照

| 想做的事 | 用這支 | 不要用 |
|----------|--------|--------|
| 單日收盤快照（個股或全市場） | `get_stock_daily_trading` | `get_stock_history`（日K視窗） |
| 個股近月日K | `get_stock_history`（stock_no＋date 必填） | `get_adjusted_price_history`（還原權息用） |
| 長期漲跌報酬比較 | `get_adjusted_price_history`（還原股價） | 未還原的日K（除權息會產生假缺口） |
| 盤中即時價 | `get_realtime_quote`（stock_nos 陣列） | `get_stock_daily_trading`（收盤後才更新） |
| 指數某日收盤行情 | `get_market_index_info`（有 category 分類） | `get_taiex_index_history`（僅加權、本月／單月） |
| 外資「持股比率」 | `get_foreign_holdings` | `get_foreign_investment_by_industry`（分業別統計） |
| 法人「單日買賣超」 | `get_twse_institutional_investors_by_stock` | `get_foreign_holdings`（存量比率，非 flow） |
| 融資融券「餘額」 | `get_margin_balance`（上市）／`get_otc_margin_balance`（上櫃） | `get_short_sale_lending_trades_history`（當日券資轉成交量值） |
| 期貨「每日行情」 | `get_daily_futures_market_report` | `get_futures_intraday`（僅最近 30 個交易日盤中） |
| 選擇權「履約價序列」 | `get_daily_options_market_report`（TXO/TEO/TFO） | `get_options_oi_change`（僅 TXO、無引數） |
| 市場多心情緒指標 | `get_put_call_ratio`（全市場 PCR） | 個股層級情緒見 `bawan-stock-sentiment-analysis.md` |
| 財報「數字」 | `get_company_income_statement` 等三表 | `get_company_profitability_analysis`（比率分析） |
| 單股技術面 | `technical_get_full_technical_analysis`（ticker） | `screening_get_bullish`（全市場選股快照） |
| 多日 OHLCV 序列（餵指標／研究用） | `market_data_get_price_history`（交易日感知快取、ISO 欄位） | `get_stock_history`（官方日K視窗、單月） |
| 標準 TA-Lib 指標（40 函式策展子集） | `technical_compute_indicator`（需 `[indicators]` 選裝） | `technical_get_rsi_analysis` 等（內建簡易公式） |
| ETF「申購贖回折溢價」 | `get_etf_daily_nav` | `get_etf_holdings`（成分股）／`get_etf_info`（基本資料） |

**注意**：個股選擇權（個股期權）本伺服器未提供 —— 期交所選擇權商品為臺指（TXO）、電子（TEO）、金融（TFO）等指數型；個股只有**股票期貨**（`get_daily_futures_market_report` 填股票代號即可）。個股層級的「選擇權情緒」以 TXO 全市場 PCR 當總經代理，見 `bawan-stock-option-analysis.md` 與 `bawan-stock-sentiment-analysis.md`。

---

# 工具型錄（278 支，依分類）

## 1. 指數與市場總覽（15 支）

大盤指數現價與歷史、市場成交熱絡度、三大法人加權成交金額、總經資料（匯率、PMI）、景氣對策燈號、臺股大事曆。大盤分析的主入口。


### get_business_cycle_indicators

查詢國發會景氣對策訊號（景氣燈號）與景氣指標（領先指標、同時指標、落後指標），每月更新，資料自 1982 年起。 燈號：紅燈(38-45分，熱絡)、黃紅燈(32-37)、綠燈(23-31，穩定)、黃藍燈(17-22)、藍燈(9-16，低迷)。

- `months`（int，預設 12）：回傳最近幾個月（預設 12，最多 60）
- `table`（str，預設 'signal'）：資料表，預設 "signal"： signal＝景氣對策訊號分數與燈號、領先/同時/落後指標綜合指數； signal_components＝燈號九項構成專案（M1B、股價指數、工業生產、出口…）； leading／coincident／lagging＝領先／同時／落後指標構成專案。可選值：signal／signal_components／leading／coincident／lagging

### get_exchange_rates

查詢中央銀行公佈的每日匯率：新臺幣及主要貿易對手通貨對美元匯率（1993 年起）。 為當日 16:00 銀行間即期交易匯率，適合觀察新臺幣升貶與外資動向。 央行約每月更新一次檔案，最近幾週的資料可能尚未納入。

- `start_date`（str）：起始日期 西元 YYYYMMDD（選填）。未指定時回傳資料中最近 10 個交易日
- `end_date`（str）：結束日期 西元 YYYYMMDD（選填，預設到最新）。區間最多回傳 120 個交易日
- `currency`（str）：幣別關鍵字（選填），例如 "新臺幣"、"NTD"、"JPY"、"人民幣"；可用逗號分隔多個

### get_market_gain_loss_statistics

查詢集中市場漲跌證券數統計表。

（無引數）

### get_market_holiday_schedule

查詢有價證券集中交易市場開（休）市日期：全年的休市日（國定假日等）與說明。

（無引數）

### get_market_index_info

查詢證交所指數收盤行情：預設最新交易日，也可回溯任意過去交易日，適合比較類股強弱。 涵蓋加權指數、類股指數（半導體類、金融保險類…）、主題指數（臺灣50、高股息…）與報酬指數。

- `date`（str）：查詢日期，格式 西元 YYYYMMDD，例如 "20260803"（選填，留空＝最新交易日）
- `category`（str，預設 'major'）：指數分類： - "major": 主要市場指數（加權、寶島、臺灣50、中型100等，預設） - "sector": 產業類指數（半導體類、金融保險類等） - "esg": ESG永續、公司治理相關指數 - "leverage": 槓桿及反向指數 - "return": 報酬指數（含股息再投資） - "thematic": 主題指數（AI、5G、半導體、電動車等） - "dividend": 高股息相關指數 - "all": 所有指數。可選值：major／sector／esg／leverage／return／thematic／dividend／all
- `keyword`（str）：指數名稱關鍵字（選填），例如 "半導體"；與 category 同時套用

### get_market_institutional_amounts_history

查詢上市市場「整體」三大法人（外資及陸資、投信、自營商）的買賣金額：買進、賣出與買賣超金額（市場層級總額， 不是個股）：預設最新交易日，可查任意過去交易日，也可查整週或整月的累計金額。 適合回答「外資今天／上週／這個月在上市市場總共買超或賣超多少錢」。 個股的法人買賣超排行請用 get_twse_institutional_investors_summary；單一個股明細請用 get_twse_institutional_investors_by_stock；上櫃市場請用 get_otc_institutional_summary。

- `date`（str）：日期 西元 YYYYMMDD（選填，留空＝最新交易日）。period 為 week／month 時指該日所在的週或月
- `period`（str，預設 'day'）：day（單日，預設）、week（該週合計）、month（該月合計，當月為月初至今）。可選值：day／week／month

### get_market_turnover_history

查詢臺灣上市市場每日成交量值（成交量、成交值，觀察量能）與發行量加權股價指數。 回傳指定月份每一個交易日的市場成交股數、成交金額、成交筆數、加權指數收盤與漲跌點數。 與 get_daily_market_trading_info（上游 OpenAPI 版，本伺服器未收錄）不同：openapi 版只回傳最近約 12 個交易日的 滾動視窗，無法指定過去月份；此工具可查任意過去月份。

- `date`（str）：欲查詢的月份，格式 西元 YYYYMMDD（日期隨意，例如 "20260601" 查 2026 年 6 月整月；留空＝本月）

### get_otc_index

查詢櫃買市場（上櫃）指數歷史行情，包含開高低收、漲跌幅。

- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_taiex_index_history

查詢發行量加權股價指數（大盤）每日開高低收：預設本月，也可查任意過去月份。 與個股的 get_stock_history 對應，但查的是大盤指數本身，適合大盤走勢/K線分析。

- `date`（str）：欲查詢的月份，格式 西元 YYYYMMDD（日期隨意，例如 "20260601" 查 2026 年 6 月整月；留空＝本月）

### get_taiwan_50_index_history

查詢臺灣50指數歷史資料。

（無引數）

### get_taiwan_island_index_history

查詢寶島股價指數歷史資料。

（無引數）

### get_taiwan_pmi

查詢國發會臺灣採購經理人指數：製造業 PMI 與非製造業 NMI，每月更新（2012 年起）。 指數 50 以上代表擴張、50 以下代表緊縮，是景氣的領先參考指標。

- `months`（int，預設 12）：回傳最近幾個月（預設 12，最多 60）

### get_taiwan_total_return_index

查詢發行量加權股價報酬指數。

（無引數）

### get_twse_events

查詢證交所活動訊息。

- `top`（int，預設 10）：回傳筆數上限（預設10），填0則回傳全部。

### get_twse_news

查詢證交所新聞。

- `start_date`（str）：起始日期（格式 西元 YYYYMMDD），預設為當月第一天
- `end_date`（str）：結束日期（格式 西元 YYYYMMDD），預設為當月最後一天

## 2. 個股行情與交易（23 支）

個股／ETF 的單日行情、日K歷史、月K、年K、月均價、漲跌統計、即時報價、盤後與零股、上櫃行情與估值。


### get_adjusted_price_history

查詢上市或上櫃股票的「還原權息」日K（還原股價）：把除權息造成的價格缺口還原，才能正確比較長期漲跌與報酬。 以證交所／櫃買中心公告的除權息參考價計算還原因子（參考價÷除權息前收盤價），往前回溯調整。

- `code`（str，必填）：股票代號，例如 "2330"、"6488"（自動判斷上市或上櫃）
- `start_month`（str）：起始月份 西元 YYYYMM（選填，預設最近 3 個月）
- `end_month`（str）：結束月份 西元 YYYYMM（選填，預設同 start_month）。區間最多 12 個月

### get_after_hours_trading

查詢集中市場盤後定價交易。

- `code`（str）：股票代號（選填，預設全部）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_cross_market_trading_info

查詢每日上市上櫃跨市場成交資訊。

- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_odd_lot_trading_quotes

查詢集中市場零股交易行情單。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_otc_daily

查詢上櫃（OTC）市場的單日收盤行情：預設最新交易日（含權證等全部證券），也可指定過去日期 （清單為股票及 ETF；指定權證代號時會自動查詢全部證券）。 可查單一個股或整個市場的快照。單一上櫃股票整月日K請用 get_otc_stock_history。 注意：指定 date 時資料來自櫃買中心網站，成交量值「不含定價交易」且沒有均價欄； 不帶 date（最新交易日）時含定價交易並附均價。

- `date`（str）：查詢日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `stock_no`（str）：股票代號（選填）
- `name`（str）：名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_otc_exright

查詢上櫃股票除權除息計算結果：預設今天與下一個交易日，也可指定任意過去區間。 可用於還原權息、計算填權息。上市股票請用 get_exright_results_history。

- `start_date`（str）：起始日期 西元 YYYYMMDD（選填，留空＝今天起）
- `end_date`（str）：結束日期 西元 YYYYMMDD（選填，預設同 start_date）
- `stock_no`（str）：股票代號（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_otc_odd_lot

查詢上櫃零股（不足一張）交易行情，包含零股成交價、成交量、成交金額。 可指定股票代號只查單一個股。

- `stock_no`（str）：股票代號（選填），若指定則只回傳該股票的零股資料
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁；指定 stock_no 時忽略）

### get_otc_stock_history

查詢上櫃個股「指定月份」的每日成交資訊（日K／K線、歷史股價：開高低收、成交量值）。 與 get_otc_daily（OpenAPI，僅最新一日）不同，可回溯任意過去月份。 上市股票請改用 get_stock_history。

- `code`（str，必填）：上櫃股票代號，例如 "6488"
- `date`（str，必填）：該月任一天，格式 西元 YYYYMMDD，例如 "20260801"（會回傳 2026 年 8 月整月）

### get_otc_valuation

查詢上櫃股票本益比、殖利率、股價淨值比：預設最新交易日，也可指定過去日期。 與上市的 get_stock_valuation_ratios 對應。

- `date`（str）：查詢日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `stock_no`（str）：股票代號（選填）
- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_pe_river_chart

查詢個股本益比河流圖：近 N 年日行情每 5 個交易日抽樣，逐日比對估值資料計算 PER 的 5/25/50/75/95 百分位帶，並把當前本益比定位到帶上（偏低/合理/偏高）。上櫃個股估值資料覆蓋較淺時以 data_notes 提示。

- `symbol`（str）：四位數字股票代號（必填，例：2330）
- `years`（int，預設 3）：回溯年數（1–10）

回傳：`bands`（五條百分位帶）、`current`（當前 PER 落帶位置與判定）、`history`（抽樣點序列）、`data_notes`。

### get_real_time_trading_stats

查詢每5秒委託成交統計。

- `limit`（int，預設 20）：顯示最新幾筆（預設 20，從最新時間往回計算）

### get_realtime_quote

查詢臺灣股票盤中即時報價（目前股價），支援同時查詢多支股票。 上市股與上櫃股皆可查，系統自動判斷字首。 盤後回傳最後成交價。

- `stock_nos`（list，必填）：股票代號列表，例如 ["2330", "0050", "2317"]

### get_securities_trading_changes

查詢集中市場證券變更交易。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_stock_daily_trading

查詢上市股票單日成交資訊（收盤行情：開高低收、漲跌、成交量值與筆數、本益比）：預設最新交易日， 也可指定過去日期；可查單一個股，或全市場收盤行情的快照用於篩選。 單一股票一整個月的日K請用 get_stock_history。

- `date`（str）：查詢日期，格式 西元 YYYYMMDD，例如 "20260610"（選填，留空＝最新交易日）
- `stock_no`（str）：股票代號（選填），指定則只回傳該股票
- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_stock_history

查詢臺灣上市股票歷史日K資料（歷史股價、K線）。 一次回傳指定月份的每日 OHLCV 資料，從 2010 年至今皆可查。

- `stock_no`（str，必填）：股票代號，例如 "2330"（臺積電）、"0050"（元大臺灣50）
- `date`（str，必填）：欲查詢的月份，格式 西元 YYYYMMDD（日期隨意，例如 "20250101" 查 2025 年 1 月整月）

### get_stock_monthly_average

查詢上市個股當月每日收盤價及月平均收盤價：預設本月，也可查任意過去月份，適合評估月線趨勢。

- `stock_no`（str，必填）：股票代號，例如 "2330"
- `date`（str）：查詢月份 西元 YYYYMMDD（日期隨意，例如 "20250101" 查 2025 年 1 月；留空＝本月）

### get_stock_monthly_trading

查詢上市個股月成交資訊（每月一筆：最高價、最低價、加權平均價、成交量值、週轉率）。 預設今年至今每個月，也可查過去年度的全部 12 個月。

- `stock_no`（str，必填）：股票代號，例如 "2330"（臺積電）
- `date`（str）：任意日期 西元 YYYYMMDD，僅年份有效，例如 "20250101" 查民國114年整年（留空＝今年）

### get_stock_price_changes

查詢上市個股股價升降幅度。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_stock_yearly_trading

查詢個股歷年成交資訊（最高價、最低價、收盤平均價），資料可回溯數十年。 與 get_stock_monthly_trading（單一年度逐月）互補，此工具是「每年一筆」的長期彙總， 適合看個股長期價格區間演變。

- `stock_no`（str，必填）：股票代號，例如 "2330"（臺積電）

### get_top_20_volume_stocks

查詢集中市場每日成交量前二十名證券。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 20）：回傳筆數上限（預設 20）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### market_data_get_price_history

取得個股 OHLCV 價格歷史（maverick 移植、交易日感知智慧快取）：以 TWSE 交易日曆為準，
只向官方來源抓取缺失區間並寫入本地 SQLite 快取後回傳完整視窗；併發重新整理以 CAS
generation 防止互相覆寫。適合喂給指標計算或研究流程。

- `ticker`（str，必填）：股票代號，例如 "2330"
- `start_date`（str）：起始日 YYYY-MM-DD（選填；預設＝end_date 前 365 天）
- `end_date`（str）：結束日 YYYY-MM-DD（選填；預設＝今天）

回傳 `{"status": "success", "ticker", "columns", "index", "data", "record_count"}`
（pandas split-orient JSON）或 `{"status": "error", "error": ...}`。

### market_data_get_price_history_batch

批次取得多檔個股 OHLCV 價格歷史（同上前述快取，單次上限 50 檔）。單一 ticker 失敗隔離在
results 內、不影響其他檔；共用的日期無效或超過上限則整批失敗。頂層恆為 `status=success`
（含部分失敗情形），呼叫端先統一分支再看 `results` 內各 ticker 的 status。

- `tickers`（list[str]，必填）：股票代號陣列，例如 ["2330", "2317"]
- `start_date`（str）：同 `market_data_get_price_history`（整批共用）
- `end_date`（str）：同上（整批共用）

回傳 `{"status": "success", "results": {ticker: ...}, "success_count", "error_count", "tickers"}`。

### market_data_list_symbols

列出本地價格資料庫中所有有價格歷史的標的（rtk A1 移植）：回傳代號、公司名稱、
首筆/末筆日期與 K 線根數，供快速盤點資料庫覆蓋範圍（例如判斷個股歷史起點）。

- 無引數。

回傳 `{"symbols": [{symbol, company_name, first_date, last_date, bar_count}, ...], "record_count"}`
或 `{"status": "error", "error": ...}`。

## 3. 風險標示與交易限制（13 支）

注意股、處置股、全額交割、暫停交易、當沖當賣與當沖目標、融資 Loan 限制、金融資料異常建議。交易前風險掃描必查。


### get_abnormal_accumulated_notice_stocks

查詢集中市場公佈注意累計次數異常資訊。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_daily_day_trading_targets

查詢上市股票當日沖銷交易標的與統計：預設最新交易日，也可回溯任意過去交易日。 含全市場當沖佔比、每檔可當沖股票的「暫停先賣後買」註記、當沖成交股數與買賣金額。 證交所於交易日晚間才公佈當日量值（T+2 前仍可能修正），盤中查詢當天可能只有標的清單。

- `date`（str）：查詢日期，格式 西元 YYYYMMDD，例如 "20260803"（選填，留空＝最新交易日）
- `stock_no`（str）：股票代號（選填）
- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_financial_program_abnormal_recommendations

查詢投資理財節目異常推介個股。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_margin_loan_restrictions_announcement

查詢集中市場停資停券預告表。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_market_disposal_stocks

查詢集中市場公佈處置股票。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_otc_disposal_stocks

查詢上櫃處置股票，列出當前被列為交易處置的上櫃股票、處置期間及原因。 可指定股票代號查詢特定股票是否在處置名單。

- `stock_no`（str）：股票代號（選填），若指定則只回傳該股票資料

### get_otc_warning_stocks

查詢上櫃注意股票，列出當前被列為交易注意的上櫃股票及其警示原因。 可指定股票代號查詢特定股票是否在注意名單。

- `stock_no`（str）：股票代號（選填），若指定則只回傳該股票資料

### get_stocks_no_price_change_first_five_days

查詢上市個股首五日無漲跌幅。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_suspended_day_trading_announcement

查詢集中市場暫停先賣後買當日沖銷交易標的預告表。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_suspended_day_trading_history

查詢集中市場暫停先賣後買當日沖銷交易歷史查詢。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_suspended_listed_companies

查詢終止上市公司。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_suspended_trading_stocks

查詢集中市場暫停交易證券。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_today_notice_stocks

查詢集中市場當日公佈注意股票。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

## 4. 籌碼面與法人動向（20 支）

外資／投信／投顧／自營商個股買賣超與加權成交、分業別外資、集保股權分散、融資融券餘額與券資轉、內部人持股變化、大股東、大宗交易。


### get_block_trades_detail

查詢集中市場鉅額交易逐筆明細（含配對交易、盤後鉅額等交易別）。 與 get_block_trades_daily（上游 OpenAPI 版，本伺服器未收錄；僅有量值統計總數）不同，此工具回傳每一筆 鉅額交易的個股代號、交易別、成交價與成交量金額。 注意：來源端點不支援伺服器端股票代號篩選，stock_no/name 為本地端過濾。

- `date`（str，必填）：查詢日期，格式 西元 YYYYMMDD，例如 "20260610"（需為交易日）
- `stock_no`（str）：股票代號（選填），指定則只回傳該股票的鉅額交易
- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_block_trades_monthly

查詢集中市場鉅額交易月成交量值統計。

- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_block_trades_yearly

查詢集中市場鉅額交易年成交量值統計。

- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_company_daily_insider_trades_preannounced

根據股票代號查詢上市公司每日內部人持股轉讓事前申報表-持股轉讓日報表。

- `code`（str，必填）

### get_company_daily_insider_trades_untransferred

根據股票代號查詢上市公司每日內部人持股轉讓事前申報表-持股未轉讓日報表。

- `code`（str，必填）

### get_company_insider_holding_changes

查詢公司內部人（董監、經理人、持股10%以上大股東及其配偶子女）的每月持股異動 （公開資訊觀測站）：預設最新月份，也可查過去月份。可看出誰在集中市場買賣、設質或解質。

- `code`（str，必填）：股票代號，例如 "2330"
- `year`（str）：年度，西元或民國（選填；與 month 同時留空＝最新月份）
- `month`（str）：月份 1～12（選填）
- `only_changed`（bool，預設 True）：只列本月有增減的申報人（預設 True）；False 則列出全部申報人

### get_company_major_shareholders

根據股票代號查詢上市公司持股逾10%大股東名單。

- `code`（str，必填）

### get_daily_securities_lending_volume

查詢上市上櫃股票當日可借券賣出股數。

- `limit`（int，預設 50）：回傳筆數上限（每市場各 limit 筆，預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_foreign_holdings

查詢上市股票外資及陸資持股比率：預設最新交易日，也可指定任意過去日期，適合追蹤外資持股變化。 sort_by="ratio" 可依外資持股比率由高到低排行（例如 limit=20 即外資持股前 20 名）。 產業別匯總請用 get_foreign_investment_by_industry。

- `date`（str）：查詢日期，格式 西元 YYYYMMDD，例如 "20260610"（選填，留空＝最新交易日）
- `stock_no`（str）：股票代號（選填），指定則只回傳該股票
- `name`（str）：股票名稱關鍵字（選填）
- `sort_by`（str，預設 'code'）："code"＝依證券代號（預設）；"ratio"＝依全體外資及陸資持股比率由高到低。可選值：code／ratio
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_foreign_investment_by_industry

查詢集中市場外資及陸資投資類股持股比率表（最新一日，產業別匯總）。 個股外資持股與持股排行請用 get_foreign_holdings。

（無引數）

### get_margin_balance

查詢上市股票融資融券餘額：預設最新交易日，也可指定過去日期，用於判斷槓桿水位與多空情緒。 若指定日期非交易日，會自動往前尋找最近的交易日資料。 未指定個股時附上全市場信用交易統計（融資、融券、融資金額）。上櫃股票請用 get_otc_margin_balance。

- `date`（str）：查詢日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `stock_no`（str）：股票代號（選填），若指定則只回傳該股票的融資融券資料
- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）。全市場約 1300 檔，未分頁的完整輸出逾 100KB
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_otc_foreign_holdings

查詢上櫃股票僑外資及陸資持股比例：預設最新交易日，也可指定過去日期，依持股比率由高到低排行。 與上市的 get_foreign_holdings 對應，適合追蹤外資在上櫃股的持股變化。

- `date`（str）：查詢日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `stock_no`（str）：股票代號（選填）
- `name`（str）：名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50；limit=20 即外資持股前 20 名）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_otc_institutional

查詢上櫃個股三大法人買賣超（單位：股）：可查單一股票，或做排行（例如上櫃外資買超前 20 名）。 預設最新交易日，可查任意過去交易日；預設排除權證與牛熊證。 上市股票請改用 get_twse_institutional_investors_summary（排行）或 get_twse_institutional_investors_by_stock（單一個股）；上櫃市場整體的法人買賣金額請用 get_otc_institutional_summary。

- `date`（str）：查詢日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `stock_no`（str）：股票代號（選填，指定時只回傳該股）
- `name`（str）：股票名稱關鍵字（選填）
- `category`（str）：範圍（選填）：留空＝不含權證、牛熊證（含 ETF，債券 ETF 常佔外資買賣超前幾名）； "stock"＝再排除 ETF；"etf"＝只看上櫃 ETF；"all"＝含權證；或產業程式碼，例如 "24"（半導體業）
- `sort_by`（str，預設 'total'）：依誰的買賣超排序：total（三大法人合計，預設）、foreign（外資，含外資自營商）、 trust（投信）、dealer（自營商）。可選值：total／foreign／trust／dealer
- `side`（str，預設 'abs'）：buy（只列買超，由大到小）、sell（只列賣超，由大到小）、abs（依絕對值混排，預設）。可選值：abs／buy／sell
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_otc_institutional_summary

查詢上櫃市場「整體」三大法人（外資及陸資、投信、自營商）的買進、賣出與買賣超金額（市場層級總額， 不是個股）：預設最新交易日，可查任意過去交易日，也可查整週或整月的累計金額。 上櫃個股的法人買賣超請用 get_otc_institutional；上市市場請用 get_market_institutional_amounts_history。

- `date`（str）：日期 西元 YYYYMMDD（選填，留空＝最新交易日）。period 為 week／month 時指該日所在的週或月
- `period`（str，預設 'day'）：day（單日，預設）、week（該週合計）、month（該月合計，當月為月初至今）。可選值：day／week／month
- `scope`（str，預設 'stocks'）：stocks（上櫃股票，預設）或 all（上櫃全部有價證券，含 ETF 等）。可選值：stocks／all

### get_otc_margin_balance

查詢上櫃股票融資融券餘額：預設最新交易日，也可回溯任意過去交易日。 上市股票請改用 get_margin_balance。

- `date`（str）：查詢日期，格式 西元 YYYYMMDD，例如 "20260803"（選填，留空＝最新交易日）
- `stock_no`（str）：股票代號（選填）
- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_shareholding_distribution

查詢個股「集保戶股權分散表」，觀察籌碼集中度：預設最新一週的完整級距表； weeks > 1 時改為逐週趨勢（最多 13 週）：每週的總人數、千張大戶／400張以上／10張以下散戶的 持股比例與人數，以及較前一週的增減，可看出大戶是在增持還是減持。 資料來自臺灣集中保管結算所，每週更新（通常週五／週六公佈前一個交易週的資料）， 上市、上櫃、興櫃、ETF 皆可查。

- `code`（str，必填）：證券代號，例如 "2330"、"0050"
- `weeks`（int，預設 1）：週數（預設 1＝最新一週的完整 17 級距表；2～13＝逐週趨勢，每多一週多一次查詢，較慢）

### get_short_sale_lending_balance_history

查詢信用額度總量管制餘額表：融券賣出餘額與借券賣出餘額。 與 get_margin_balance（融資融券）不同，此工具涵蓋借券賣出（證券出借）的餘額面。

- `date`（str，必填）：查詢日期，格式 西元 YYYYMMDD，例如 "20260610"（需為交易日）
- `stock_no`（str）：股票代號（選填），指定則只回傳該股票
- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_short_sale_lending_trades_history

查詢當日融券賣出與借券賣出成交量值。 與 get_short_sale_lending_balance_history（餘額）互補，此工具是「當日實際成交」的量與金額。

- `date`（str，必填）：查詢日期，格式 西元 YYYYMMDD，例如 "20260610"（需為交易日）
- `stock_no`（str）：股票代號（選填），指定則只回傳該股票
- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_twse_institutional_investors_by_stock

查詢上市個股（或 ETF、權證）某一天的三大法人買賣超完整明細（單位：股）： 預設最新交易日，可查任意過去交易日。 要找「哪些股票被法人買超／賣超最多」請用 get_twse_institutional_investors_summary； 上櫃股票請用 get_otc_institutional(stock_no=...)。

- `stock_no`（str，必填）：股票代號，例如 "2330"（臺積電）、"0050"（元大臺灣50）
- `date`（str）：查詢日期 西元 YYYYMMDD（選填，留空＝最新交易日）

### get_twse_institutional_investors_summary

查詢上市「個股」三大法人買賣超排行（單位：股）：例如外資買超前 20 名、投信賣超最多的股票。 預設最新交易日，可查任意過去交易日；預設排除權證與牛熊證。 市場整體的法人買賣金額請用 get_market_institutional_amounts_history； 單一個股的完整明細請用 get_twse_institutional_investors_by_stock；上櫃股票請用 get_otc_institutional。

- `date`（str）：查詢日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `category`（str）：範圍（選填）：留空＝不含權證、牛熊證（含 ETF）；"stock"＝再排除 ETF （仍含少數特別股、ETN、受益證券）；"etf"＝只看 ETF；"all"＝含權證； 或產業程式碼，例如 "24"（半導體業）、"28"（電子零元件業）
- `sort_by`（str，預設 'total'）：依誰的買賣超排序：total（三大法人合計，預設）、foreign（外資，含外資自營商）、 trust（投信）、dealer（自營商）。可選值：total／foreign／trust／dealer
- `side`（str，預設 'abs'）：buy（只列買超，由大到小）、sell（只列賣超，由大到小）、abs（買超與賣超依絕對值混排，預設）。可選值：abs／buy／sell
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

## 5. 公司資料與治理（40 支）

公司概況與概覽、董監事持股與質押、股東會、治理評鑑與法規、重大訊息、違規與罰則、反托拉斯訴訟、庫藏股、融資背書、上櫃／上市審議進度。


### get_companies_cumulative_voting

查詢上市公司採累積投票制、全額連記法、候選人提名制選任董監事及當選資料彙總表。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_companies_ownership_changes_business_scope

查詢上市公司經營權及營業範圍異(變)動專區-經營權異動且營業範圍重大變更停止買賣公司。

- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_companies_ownership_changes_business_scope_trading

查詢上市公司經營權及營業範圍異(變)動專區-經營權異動且營業範圍重大變更列為變更交易公司。

- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_companies_with_anticompetitive_losses

查詢所有已申報反競爭行為法律訴訟損失的上市公司（排除零值及N/A）。

（無引數）

### get_companies_with_business_scope_changes

查詢上市公司經營權及營業範圍異(變)動專區-營業範圍重大變更公司。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_companies_with_independent_directors

查詢上市公司獨立董監事兼任情形彙總表。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_companies_with_ownership_changes

查詢上市公司經營權及營業範圍異(變)動專區-經營權異動公司。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_company_anticompetitive_litigation

根據股票代號查詢上市公司反競爭行為法律訴訟損失資訊。

- `code`（str，必填）

### get_company_board_info

根據股票代號查詢上市公司董事會資訊。

- `code`（str，必填）

### get_company_board_insufficient_shares

查詢上市公司董事、監察人持股不足法定成數彙總表。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_company_board_insufficient_shares_consecutive

查詢上市公司董事、監察人持股不足法定成數連續達3個月以上彙總表。

（無引數）

### get_company_board_pledged_shares

查詢上市公司董事、監察人質權設定佔董事及監察人實際持有股數彙總表。

（無引數）

### get_company_board_shareholdings

查詢公司董事、監察人、經理人及大股東的持股與設質（質押）明細（公開資訊觀測站）：預設最新月份， 也可查過去月份。上市、上櫃、興櫃、公發公司皆可。附各類董監持股合計與設質比例。

- `code`（str，必填）：股票代號，例如 "2330"
- `year`（str）：年度，西元或民國（選填；與 month 同時留空＝最新月份）
- `month`（str）：月份 1～12（選填）

### get_company_ceo_dual_role

查詢上市公司董事長是否兼任總經理。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_company_consolidated_director_compensation

根據股票代號查詢上市公司合併報表董事酬金相關資訊。

- `code`（str，必填）

### get_company_consolidated_supervisor_compensation

根據股票代號查詢上市公司合併報表監察人酬金相關資訊。

- `code`（str，必填）

### get_company_director_compensation

根據股票代號查詢上市公司董事酬金相關資訊。

- `code`（str，必填）

### get_company_financial_reports_supervisor_acknowledgment

根據股票代號查詢上市公司財務報告經監察人承認情形。

- `code`（str，必填）

### get_company_governance_info

根據股票代號查詢上市公司公司治理資訊。

- `code`（str，必填）

### get_company_governance_regulations

根據股票代號查詢上市公司公司治理之相關規程規則。

- `code`（str，必填）

### get_company_information_disclosure_violations

根據股票代號查詢上市公司違反資訊申報、重大訊息及說明記者會規定專區。

- `code`（str，必填）

### get_company_investor_communications

根據股票代號查詢上市公司投資人溝通資訊。

- `code`（str，必填）

### get_company_lending_and_guarantees

查詢公司背書保證與資金貸與餘額（公開資訊觀測站）：預設最新月份，也可查過去月份。 用於評估公司（含子公司）對外資金貸放與背書保證的風險曝險，含對大陸地區背書保證。

- `code`（str，必填）：股票代號，例如 "2317"
- `year`（str）：年度，西元或民國（選填；與 month 同時留空＝最新月份）
- `month`（str）：月份 1～12（選填）

### get_company_major_news

查詢重大訊息（公開資訊觀測站），上市、上櫃、興櫃、公發公司皆可。 指定 code：列出該公司某年度的重大訊息（由新到舊，每則附符合條款、事實發生日與說明全文）。 不指定 code：列出某一天全市場的重大訊息主旨（預設最近一個有公告的日子）。

- `code`（str）：股票代號（選填），例如 "2330"
- `date`（str）：發言日期 西元 YYYYMMDD（選填）。搭配 code 時只看該日；不搭配 code 時查該日全市場
- `year`（str）：年度，西元或民國（選填，僅搭配 code；預設今年）
- `market`（str）：市場別篩選（選填，僅全市場模式）：sii 上市、otc 上櫃、rotc 興櫃、pub 公發。可選值：／sii／otc／rotc／pub
- `limit`（int，預設 50）：回傳則數上限（預設 50；指定 code 時每頁最多 10 則，因每則全文需另外查詢）
- `offset`（int，預設 0）：跳過前 N 則（預設 0，搭配 limit 分頁）

### get_company_ownership_and_control

根據股票代號查詢上市公司持股及控制力資訊。

- `code`（str，必填）

### get_company_product_lifecycle

根據股票代號查詢上市公司產品生命週期資訊。

- `code`（str，必填）

### get_company_profile

根據股票代號查詢上市公司基本資料（公司資料）：產業別、董事長、總經理、成立與上市日期、實收資本額、地址、網址等。

- `code`（str，必填）

### get_company_sec_regulatory_penalties

根據股票代號查詢上市公司金管會證券期貨局裁罰案件專區。

- `code`（str，必填）

### get_company_shareholder_meeting_announcements

查詢上市公司股東會公告-召集股東常(臨時)會公告資料彙總表(95年度起適用)。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_company_shareholder_meeting_announcements_by_code

根據股票代號查詢上市公司股東會公告-召集股東常(臨時)會公告資料彙總表。

- `code`（str，必填）

### get_company_shareholder_meeting_dates

查詢上市公司召開股東常(臨時)會日期、地點及採用電子投票情形等資料彙總表。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_company_shareholder_proposal_exercise

查詢上市公司股東行使提案權情形彙總表。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_company_supervisor_compensation

根據股票代號查詢上市公司監察人酬金相關資訊。

- `code`（str，必填）

### get_first_listed_foreign_stocks_daily

查詢每日第一上市外國股票成交量值。

- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_foreign_companies_applying_for_listing

查詢外國公司向證交所申請第一上市之公司。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_investor_conferences

查詢法人說明會（法說會）公告：日期、地點、擇要訊息、簡報檔案（公開資訊觀測站）。 可查某公司整年的法說會，或某月份全市場的法說會行事曆。

- `year`（str，必填）：公告年度，西元（"2026"）或民國（"115"）皆可
- `month`（str）：月份 1～12（選填）。未指定 code 時建議填寫，否則會回傳整年全市場資料
- `code`（str）：股票代號（選填），例如 "2330"
- `market`（str，預設 'sii'）：市場別：sii＝上市（預設）、otc＝上櫃、rotc＝興櫃、pub＝公開發行。可選值：sii／otc／rotc／pub
- `limit`（int，預設 30）：回傳筆數上限（預設 30）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_local_companies_applying_for_listing

查詢申請上市之本國公司（上市日期＝股票上市買賣日，尚未排定時為 —）。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_public_company_profile

根據股票代號查詢公開發行公司基本資料。

- `code`（str，必填）

### get_recently_listed_companies

查詢最近上市公司，由新到舊（上市日期＝股票上市買賣日）。

- `name`（str）：公司名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_treasury_stock_buybacks

查詢公司買回自己公司股份（庫藏股）彙總：董事會決議日、買回目的、預定股數、價格區間、 買回期間與執行結果（已買回股數、平均價格、執行率）。預設近 90 天內決議的案件。

- `start_date`（str）：董事會決議日期起 西元 YYYYMMDD（選填，預設 90 天前）
- `end_date`（str）：董事會決議日期迄 西元 YYYYMMDD（選填，預設今天）
- `market`（str，預設 'sii'）：sii＝上市（預設）、otc＝上櫃、rotc＝興櫃、pub＝公開發行。可選值：sii／otc／rotc／pub
- `code`（str）：股票代號（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

## 6. 財務、估值與股利（15 支）

綜合損益表、資產負債表、現金流量表、獲利能力分析、EPS 統計、月度營收、股利政策、除權息結果、本益比估值、同業對比。


### get_company_balance_sheet

查詢公司資產負債表（公開資訊觀測站）：預設最新一季，也可指定任意歷史季度。 上市、上櫃、興櫃、公開發行公司皆可，自動採用該公司產業的報表格式。 附前一年底與去年同期的比較欄位。

- `code`（str，必填）：股票代號，例如 "2330"
- `year`（str）：年度，西元（"2025"）或民國（"114"）皆可；留空＝最新一季
- `season`（int，預設 0）：季別 1～4；留空（0）＝最新一季。指定 year 時必填

### get_company_cash_flow_statement

查詢公司現金流量表（公開資訊觀測站）：預設最新一季，也可指定任意歷史季度。 金額為年初至該季末的累計數，並附去年同期累計比較。

- `code`（str，必填）：股票代號，例如 "2330"
- `year`（str）：年度，西元（"2025"）或民國（"114"）皆可；留空＝最新一季
- `season`（int，預設 0）：季別 1～4（第 4 季即全年）；留空（0）＝最新一季。指定 year 時必填

### get_company_dividend

查詢公司股利分派（公開資訊觀測站）：預設近兩年，也可回溯多年評估配息穩定性。 上市、上櫃、興櫃、公開發行公司皆可，季配息公司會列出每一季的股利。

- `code`（str，必填）：股票代號，例如 "2330"
- `start_year`（str）：起始年度，西元（"2021"）或民國（"110"）皆可；留空＝去年起
- `end_year`（str）：結束年度（選填，預設今年；有指定 start_year 時預設同 start_year）。區間最多 10 年
- `year_type`（str，預設 'dividend'）："dividend"＝依股利所屬年度（預設，例如 2024 年盈餘所配的股利）； "board"＝依董事會決議年度。可選值：dividend／board

### get_company_eps_statistics

根據股票代號查詢上市公司各產業EPS統計資訊。

- `code`（str，必填）

### get_company_health_check

公司財報健檢（公開資訊觀測站）：五維度 13 準則評分——獲利能力(30)、成長性(20)、財務結構(20)、配息政策(15)、公司治理(15)。輸出總分（0–100）、A–D 等級與逐準則明細（原始數值＋門檻）；計算版與 `company_fundamental_healthcheck_prompt` 五維度同源，無憑空數字。MOPS 缺料的準則標 insufficient_data 並在 `data_notes` 說明。

- `symbol`（str，必填）：股票代號，例：2330

回傳：`total_score`、`grade`、`dimensions`（逐維度準則明細）、`data_notes`。

### get_company_income_statement

查詢公司綜合損益表（公開資訊觀測站）：預設最新一季，也可指定任意歷史季度。 上市、上櫃、興櫃、公開發行公司皆可，自動採用該公司產業（一般業、金融、保險…）的報表格式。 附去年同季與年初至今累計的比較欄位。

- `code`（str，必填）：股票代號，例如 "2330"
- `year`（str）：年度，西元（"2025"）或民國（"114"）皆可；留空＝最新一季
- `season`（int，預設 0）：季別 1～4；留空（0）＝最新一季。指定 year 時必填

### get_company_monthly_revenue

查詢公司月營收（公開資訊觀測站）：預設最新公告月份，也可查任意過去月份區間。 上市、上櫃、興櫃、公開發行公司皆可。每月含當月營收、月增率（MoM）、去年同期、年增率（YoY）、 今年累計與累計年增率，以及公司對大幅變動的說明。

- `code`（str，必填）：股票代號，例如 "2330"
- `start_month`（str）：起始月份，西元 YYYYMM，例如 "202601"；留空＝最新公告月份（附上前一個月對照）
- `end_month`（str）：結束月份，西元 YYYYMM（選填，預設同 start_month）。區間最多 12 個月

### get_company_profitability_analysis

根據股票代號查詢上市公司營益分析。

- `code`（str，必填）

### get_company_profitability_analysis_summary

查詢上市公司營益分析查詢彙總表(全體公司彙總報表)。

- `order_by`（str，預設 '稅後純益率(%)'）：排序欄位（預設 稅後純益率(%)）。可用欄位：公司代號、公司名稱、營業收入(百萬元)、毛利率(%)、營業利益率(%)、稅前純益率(%)、稅後純益率(%)、年度、季別。可選值：公司代號／公司名稱／年度／季別／營業收入(百萬元)／毛利率(%)／營業利益率(%)／稅前純益率(%)／稅後純益率(%)／毛利率(%)(營業毛利)/(營業收入)／營業利益率(%)(營業利益)/(營業收入)／稅前純益率(%)(稅前純益)/(營業收入)／稅後純益率(%)(稅後純益)/(營業收入)
- `order_direction`（str，預設 'desc'）：排序方向，'asc' 為遞增，'desc' 為遞減（預設 'desc'）。可選值：asc／desc
- `limit`（int，預設 20）：回傳筆數上限（預設 20，最多 100）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_company_quarterly_audit_variance

根據股票代號查詢上市公司當季綜合損益經會計師查核(核閱)數與當季預測數差異達百分之十以上者(簡式)。

- `code`（str，必填）

### get_company_quarterly_earnings_forecast_achievement

根據股票代號查詢上市公司截至各季綜合損益財測達成情形(簡式)。

- `code`（str，必填）

### get_dividend_rights_schedule

查詢上市股票除權除息預告表：即將除權息的日期（除息日、除權日）、現金股利與配股率。

- `code`（str）：股票代號（選填）。若指定則只回傳該公司的除權息資訊。

### get_exright_results_history

查詢上市股票「已除權息」的計算結果歷史：除權息前收盤價、參考價、權值+息值。 與 get_dividend_rights_schedule（未來除權息預告）不同，這是實際除權、除息當日的結果， 可用來還原權息股價、計算填權息（填息）。資料自民國 92 年起。

- `start_date`（str，必填）：起始日期，格式 西元 YYYYMMDD，例如 "20260101"
- `end_date`（str，必填）：結束日期，格式 西元 YYYYMMDD，例如 "20260831"
- `stock_no`（str）：股票代號（選填），指定則只回傳該股票
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_industry_peers

同業比較：找出與指定股票同產業的上市、上櫃公司（最新交易日），並列本益比、淨值比、 殖利率、漲跌幅，附產業中位數與該股的排名位置。

- `code`（str，必填）：股票代號，例如 "2330"
- `sort_by`（str，預設 'pe'）：pe（本益比低→高，預設）、pb、yield、change、volume。可選值：yield／pe／pb／change／volume
- `limit`（int，預設 30）：列出的同業家數上限（預設 30，最多 500；該股一定會列出）

### get_stock_valuation_ratios

查詢上市股票本益比（P/E、PER）、殖利率、股價淨值比（P/B、PBR）：預設最新交易日，也可指定過去日期。 可查單一個股，或全市場清單用於篩選低估值個股、比較產業估值水位。

- `date`（str）：查詢日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `stock_no`（str）：股票代號（選填），指定則只回傳該股票
- `name`（str）：股票名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）。全市場逾 1000 檔，未分頁的完整輸出逾 60KB
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

## 7. ESG 與企業社會責任（17 支）

氣候管理、能源管理、溫室氣體排放、水資源、廢棄物、人才發展、社會共融、食品安全、產品品質、資訊安全、風險管理、供應鏈、CSR 報告。


### get_companies_with_csr_reports_103

查詢民國103年應編製及申報企業社會責任報告書之公司。

- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_companies_with_inclusive_finance_data

查詢所有已申報普惠金融活動的上市公司（排除零值及N/A）。

（無引數）

### get_companies_with_refineries_in_populated_areas

查詢所有已申報在人口密集區設有煉油廠的上市公司（排除零值及N/A）。

（無引數）

### get_company_climate_management

根據股票代號查詢上市公司氣候相關議題管理資訊。

- `code`（str，必填）

### get_company_community_relations

根據股票代號查詢上市公司社群關係資訊。

- `code`（str，必填）

### get_company_energy_management

根據股票代號查詢上市公司能源管理資訊。

- `code`（str，必填）

### get_company_food_safety

根據股票代號查詢上市公司食品安全資訊。

- `code`（str，必填）

### get_company_fuel_management

根據股票代號查詢上市公司燃料管理資訊。

- `code`（str，必填）

### get_company_greenhouse_gas_emissions

根據股票代號查詢上市公司溫室氣體排放資訊。

- `code`（str，必填）

### get_company_human_development

根據股票代號查詢上市公司人力發展資訊。

- `code`（str，必填）

### get_company_inclusive_finance

根據股票代號查詢上市公司普惠金融資訊。

- `code`（str，必填）

### get_company_info_security

根據股票代號查詢上市公司資訊安全資料。

- `code`（str，必填）

### get_company_product_quality_safety

根據股票代號查詢上市公司產品品質與安全資訊。

- `code`（str，必填）

### get_company_risk_management

根據股票代號查詢上市公司風險管理政策資訊。

- `code`（str，必填）

### get_company_supply_chain_management

根據股票代號查詢上市公司供應鏈管理資訊。

- `code`（str，必填）

### get_company_waste_management

根據股票代號查詢上市公司廢棄物管理資訊。

- `code`（str，必填）

### get_company_water_management

根據股票代號查詢上市公司水資源管理資訊。

- `code`（str，必填）

## 8. ETF、權證與證券商（19 支）

ETF 淨值與持股、ETF 月統計與定投排名、權證基本資料、日行情、交易人數與發行統計、證券商分公司與業務統計、中央存託金融債券贖回。


### get_broker_basic_info

查詢證券商基本資料。

- `name`（str）：券商簡稱關鍵字（選填），例如 "元大"
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_broker_branch_info

查詢證券商分公司基本資料。

- `name`（str）：券商名稱關鍵字（選填），例如 "富邦"
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_broker_electronic_trading_statistics

查詢電子式交易統計資訊。

- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_broker_gender_statistics

查詢證券商營業員男女人數統計資料。

- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_broker_headquarters_info

查詢證券商總公司基本資料。

- `name`（str）：券商名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_broker_income_expenditure

查詢各券商收支概況表資料。

- `name`（str）：券商名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_broker_monthly_statements

查詢各券商每月月計表。

- `name`（str）：券商名稱關鍵字（選填），例如 "遠智" 只回傳名稱含該字串的券商
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_broker_service_personnel

查詢券商業務別人員數。

- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_brokers_offering_regular_investment

查詢開辦定期定額業務證券商名單。

- `name`（str）：券商名稱關鍵字（選填）
- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_central_depository_bond_redemption

查詢中央登入公債補息資料表。

（無引數）

### get_etf_daily_nav

查詢 ETF 當日已發行單位數（較前日增減＝淨申購／買回）、預估淨值、折溢價與規模， 涵蓋所有投信、上市與上櫃（含債券 ETF、期貨 ETF）。盤中為投信即時預估淨值（約 15 秒更新）， 收盤後為當日最終數字。可用來檢查是否溢價過高、哪些 ETF 正大量申購或買回。

- `code`（str）：ETF 代號，可用逗號查多檔，例如 "0050" 或 "0050,00878,00679B"（留空＝列排行）
- `sort_by`（str，預設 'scale'）：未指定 code 時的排序：scale（規模，預設）、premium（溢價最高）、 discount（折價最深）、creation（單位數增加最多）、redemption（單位數減少最多）。可選值：scale／premium／discount／creation／redemption
- `limit`（int，預設 30）：排行筆數（預設 30，最多 100）

### get_etf_holdings

查詢 ETF 成分股（constituents）／持股明細（投信投顧公會「基金投資明細」，涵蓋所有投信、上市與上櫃）。 預設為每月前十大持股（2021-08 起，約次月第 10 個營業日公佈上月資料）； quarterly=True 改為每季佔基金淨資產 1% 以上的全部持股（2021-09 起）。 每筆列出標的名稱、代號（臺股代號或國外 ISIN）、上市／上櫃／國外等種類、佔淨值比例與金額。 槓桿型、反向型 ETF 多半隻持有期貨與現金，不在明細中；期貨 ETF 與外幣級別代號不在投信投顧公會資料中。

- `code`（str，必填）：ETF 代號，例如 "0050"、"00878"、"00981A"、"00679B"
- `period`（str）：月份 西元 YYYYMM（選填，留空＝最新一期）。quarterly=True 時須為季末月，例如 "202606"
- `quarterly`（bool，預設 False）：False＝每月前十大（預設）；True＝每季佔淨值 1% 以上的全部持股

### get_etf_info

查詢 ETF 基本資料，涵蓋所有投信、上市與上櫃（含債券 ETF、主動式 ETF）。 指定 code 時列出單一 ETF 的完整資料：經理公司、成立／上市日、分類、追蹤指數、配息頻率、 經理人、保管機構；上櫃 ETF 另有管理費、保管費與交易規則。 不指定 code 時列出 ETF 清單，可用 issuer／category／keyword 篩選。

- `code`（str）：ETF 證券代號，例如 "0050"、"00679B"、"00981A"（選填，留空＝列清單）
- `issuer`（str）：投信名稱關鍵字，例如 "元大"、"國泰"（列清單時篩選）
- `category`（str）：分類關鍵字，例如 "債券"、"國外"、"槓桿"、"反向"、"上櫃"（列清單時篩選）
- `keyword`（str）：代號、名稱或追蹤指數關鍵字，例如 "高股息"、"S&P"（列清單時篩選）
- `limit`（int，預設 50）：清單筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_etf_monthly_stats

查詢 ETF 每月統計（投信投顧公會月報，涵蓋所有投信、上市與上櫃）：基金規模與市佔、 單位淨值、受益權單位數、受益人數（自然人／法人）、當月申購與買回金額、定期定額扣款 筆數／戶數／金額。資料自 2007 年起，通常於次月中旬公佈上月資料。 指定 code 時列出該 ETF 逐月趨勢；不指定時列出單月全市場排行。

- `code`（str）：ETF 代號，例如 "0050"、"00679B"（留空＝單月排行）
- `months`（int，預設 6）：指定 code 時的月數（預設 6，最多 24；每多一個月多一次查詢，約 2–4 秒）
- `period`（str）：月份 西元 YYYYMM（選填，留空＝最新一個月）。指定 code 時為趨勢的最新月份
- `sort_by`（str，預設 'scale'）：排行依據：scale（規模，預設）、holders（受益人數）、net_flow（淨申購金額）、 regular（定期定額扣款金額）。可選值：scale／holders／net_flow／regular
- `limit`（int，預設 30）：排行筆數（預設 30，最多 100）

### get_etf_regular_investment_ranking

查詢定期定額交易戶數統計排行月報表。

（無引數）

### get_warrant_basic_info

查詢上市權證基本資料彙總表。

- `code`（str）：權證代號（選填）。若指定則只回傳該權證資料。
- `limit`（int，預設 50）：未指定 code 時的回傳筆數上限（預設 50）
- `offset`（int，預設 0）：未指定 code 時跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_warrant_daily_trading

查詢上市認購(售)權證每日成交資料檔。

- `code`（str）：權證代號（選填）。若指定則只回傳該權證成交資料。
- `limit`（int，預設 50）：未指定 code 時的回傳筆數上限（預設 50）
- `offset`（int，預設 0）：未指定 code 時跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_warrant_trader_count

查詢上市認購(售)權證交易人數檔。

（無引數）

### get_warrant_yearly_issuance_statistics

查詢上市認購(售)權證年度發行量概況統計表。

- `limit`（int，預設 50）：回傳筆數上限（預設 50）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

## 9. 期貨與選擇權（22 支）

期交所（TAIFEX）期貨與選擇權每日行情、三大法人期權.flow、大額交易人未平倉、Put/Call Ratio、Delta、保證金、年／月統計。注意各工具的區間上限。選擇權計算五工具：前四支（`options_compute_payoffs`／`options_implied_volatility`／`options_greeks`／`options_iv_surface`）為 Black-76 域純 numpy 計算（無 scipy）、無 I/O，吃呼叫端供給的輸入；`options_iv_surface_live` 為 live-fetch wrapper（自動抓 FinMind TXO 結算價＋TAIFEX 標的期貨價計算曲面，需 `FINMIND_API_TOKEN` 環境變數）。資料餵入沿用既有 TAIFEX／FinMind 工具。


### get_annual_trading_volume

查詢各期貨商品年成交量統計，包含年度總成交量、交易日數及平均日成交量。 可用於長期趨勢分析與商品流動性比較。 留空 contract 則顯示全部商品。

- `contract`（str）：期貨契約程式碼，例如 TX、MTX。留空則顯示全部。

### get_daily_futures_market_report

查詢期貨每日交易行情（開高低收、漲跌、成交量、結算價、未平倉量、最後最佳買賣價）： 預設最新交易日，也可指定任意過去區間（最長一個月，資料可回溯至 2020 年以前）。 常用契約程式碼：TX（臺股期貨，俗稱臺指期）、MTX（小型臺指）、TE（電子期貨）、TF（金融期貨）。 也可直接填股票／ETF 代號（例如 "2330"、"0050"），會列出該標的所有股票期貨契約 （標準型與小型，例如臺積電 CDF、QFF）。

- `contract`（str，預設 'TX'）：期貨契約程式碼，預設 TX；或股票／ETF 代號。留空則列出所有可用契約程式碼
- `start_date`（str）：起始日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `end_date`（str）：結束日期 西元 YYYYMMDD（選填，預設同 start_date）。區間不可超過一個月

### get_daily_options_market_report

查詢選擇權每日交易行情：預設最新交易日，也可指定任意過去區間（最長一個月）。 未指定 contract_month 時，每個交易日只列有成交的履約價，依成交量由大到小取前 limit 筆，並附上可用到期月份； 指定 contract_month 時列出該到期月份的完整履約價序列。 常用契約程式碼：TXO（臺指選擇權）、TEO（電子選擇權）、TFO（金融選擇權）。

- `contract`（str，預設 'TXO'）：選擇權契約程式碼，預設 TXO。留空則列出所有可用契約程式碼
- `start_date`（str）：起始日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `end_date`（str）：結束日期 西元 YYYYMMDD（選填，預設同 start_date）。區間不可超過一個月
- `contract_month`（str）：到期月份/週次，例如「202610」或「202610W1」（選填）
- `call_put`（str）：篩選「買權」或「賣權」，留空則顯示全部
- `limit`（int，預設 30）：未指定 contract_month 時，每個交易日顯示的筆數（依成交量排序，預設 30）

### get_futures_institutional

查詢三大法人（自營商、投信、外資及陸資）期貨與選擇權分計交易：預設最新交易日， 也可回溯任意區間（最長 92 天，約近 3 年內）。外資期貨淨未平倉是臺股最常引用的籌碼指標之一； 期貨與選擇權並列，方便比較兩者佈局是否一致。期貨+選擇權合計請用 get_institutional_general。

- `start_date`（str）：起始日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `end_date`（str）：結束日期 西元 YYYYMMDD（選填，預設同 start_date）。區間不可超過 92 天

### get_futures_intraday

查詢期貨「盤中走勢」：由期交所每筆成交資料彙總成分鐘 K 線（分K），看一整天的多空拉鋸， 而不只是收盤價。可查最近 30 個交易日（日盤 08:45–13:45、夜盤 15:00–次日 05:00）。 列出當日開高低收與高低點出現時間、振幅、均價、成交最集中的時段，以及每根 K 線。

- `contract`（str，預設 'TX'）：期貨商品代號，預設 TX（臺股期貨）；也可填 MTX、TMF、TE、TF， 或股票／ETF 代號（例如 "2330"），會自動換成對應的股票期貨。留空則列出當日所有商品代號
- `date`（str）：交易日 西元 YYYYMMDD（選填，留空＝最近一個交易日）；夜盤屬於隔天的交易日
- `interval`（int，預設 5）：K 線分鐘數，1、5（預設）、15、30、60。可選值：1／5／15／30／60
- `session`（str，預設 'day'）：day（日盤，預設）、night（夜盤）、all（夜盤＋日盤）。可選值：day／night／all
- `month`（str）：到期月份，例如 "202611"、"202610W4"（選填，留空＝當日成交量最大的月份，通常是近月）

### get_index_futures_margin

查詢股價指數類期貨與選擇權保證金一覽表，包含結算保證金、維持保證金、原始保證金。 留空 contract 則顯示全部商品。

- `contract`（str）：商品名稱（中文），例如「臺股期貨」。留空則顯示全部。

### get_institutional_general

查詢三大法人（自營商、投信、外資及陸資）期貨與選擇權「合計」的整體交易總表： 預設最新交易日，也可回溯任意區間（最長 92 天，約近 3 年內）。 期貨、選擇權分開並列請用 get_futures_institutional。

- `start_date`（str）：起始日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `end_date`（str）：結束日期 西元 YYYYMMDD（選填，預設同 start_date）。區間不可超過 92 天

### get_institutional_traders_by_futures

查詢三大法人各期貨契約的交易與未平倉：預設最新交易日，也可回溯任意區間（最長 92 天）。

- `contract`（str）：契約程式碼（例如 TXF 臺股期貨、MXF 小型臺指、EXF 電子期貨）或中文名稱 （例如「臺股期貨」）；留空＝全部契約。注意此處程式碼與 get_daily_futures_market_report 的 TX/MTX 不同
- `start_date`（str）：起始日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `end_date`（str）：結束日期 西元 YYYYMMDD（選填，預設同 start_date）。區間不可超過 92 天

### get_institutional_traders_by_options

查詢三大法人各選擇權契約（買權+賣權合計）的交易與未平倉：預設最新交易日，也可回溯任意區間（最長 92 天）。 買權、賣權分開請用 get_institutional_traders_calls_puts。

- `contract`（str）：契約程式碼（例如 TXO 臺指選擇權）或中文名稱（例如「臺指選擇權」）；留空＝全部契約
- `start_date`（str）：起始日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `end_date`（str）：結束日期 西元 YYYYMMDD（選填，預設同 start_date）。區間不可超過 92 天

### get_institutional_traders_calls_puts

查詢三大法人選擇權買賣權分計（CALL 與 PUT 分開）：預設最新交易日，也可回溯任意區間（最長 92 天）。 觀察法人對後市看法的重要指標，外資偏多時 CALL 淨買方未平倉通常增加。

- `contract`（str）：契約程式碼（例如 TXO）或中文名稱（例如「臺指選擇權」）；留空＝全部契約
- `call_put`（str）：篩選 CALL 或 PUT，留空則顯示全部
- `start_date`（str）：起始日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `end_date`（str）：結束日期 西元 YYYYMMDD（選填，預設同 start_date）。區間不可超過 92 天

### get_large_traders_futures_oi

查詢期貨大額交易人（前五大、前十大）未沖銷部位，觀察大戶持倉方向：預設最新交易日， 也可回溯任意區間（最長一個月）。前五大、前十大部位集中度越高，代表市場籌碼越集中。 常用契約：TX（臺股期貨，含 MTX 折算）、MTX、TE、TF。

- `contract`（str，預設 'TX'）：期貨契約程式碼，預設 TX。留空則列出所有可用契約程式碼
- `start_date`（str）：起始日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `end_date`（str）：結束日期 西元 YYYYMMDD（選填，預設同 start_date）。區間不可超過一個月

### get_large_traders_options_oi

查詢選擇權大額交易人（前五大、前十大）未沖銷部位，觀察大戶選擇權佈局：預設最新交易日， 也可回溯任意區間（最長一個月）。常用契約：TXO（臺指選擇權）。

- `contract`（str，預設 'TXO'）：選擇權契約程式碼，預設 TXO。留空則列出所有可用契約程式碼
- `call_put`（str）：篩選「買權」或「賣權」，留空則顯示全部
- `start_date`（str）：起始日期 西元 YYYYMMDD（選填，留空＝最新交易日）
- `end_date`（str）：結束日期 西元 YYYYMMDD（選填，預設同 start_date）。區間不可超過一個月

### get_monthly_trading_statistics

查詢期貨或選擇權市場上個月的交易人結構統計，依商品類別（股價指數、股票、商品、匯率）分類， 顯示各型別交易人（散戶、自營商、投信、外資、期貨自營商）的買賣量與月底未平倉量。

- `market`（str，預設 'futures'）：futures（期貨，預設）或 options（選擇權）。可選值：futures／options

### get_options_delta

查詢選擇權每日 Delta 值，可用於瞭解各履約價的風險敏感度與隱含方向性。 Delta 接近 1（或 -1）代表深度價內，接近 0 代表深度價外。 因資料量龐大（TXO 每月逾 200 筆），建議指定 contract_month 縮小範圍。

- `contract`（str，預設 'TXO'）：選擇權契約程式碼，預設 TXO。留空則列出所有可用契約程式碼。
- `contract_month`（str）：到期月份/週次，例如「202605」或「202605W1」。留空則列出可用月份。
- `call_put`（str）：篩選「買權」或「賣權」，留空則顯示全部。

### get_options_oi_change

查詢臺指選擇權每日未平倉量增減，顯示今日與前一交易日的未平倉量及變化量。 未平倉大幅增加代表新部位建立，大幅減少代表部位了結或到期。

（無引數）

### get_put_call_ratio

查詢臺指選擇權 Put/Call Ratio（PCR、賣買權比），衡量市場多空情緒（恐慌與樂觀程度）的指標：預設近 30 天， 也可指定任意過去區間。PCR > 1.5 通常視為過度悲觀，< 0.5 通常視為過度樂觀。

- `start_date`（str）：起始日期，格式 西元 YYYYMMDD，例如 "20260501"（選填，留空＝近 30 天）
- `end_date`（str）：結束日期，格式 西元 YYYYMMDD（選填，預設同 start_date）。區間不可超過 30 天

### get_stock_futures_margin

查詢股票期貨保證金一覽表，顯示各股票期貨的保證金率及分組級距。 留空 stock_code 則顯示全部；可輸入股票代號（如 2330）或期貨契約程式碼（如 TXF）。

- `stock_code`（str）：股票代號（如 2330）或期貨契約程式碼（如 CAF）。留空則顯示全部。

### options_compute_payoffs

期權組合到期損益（payoff）曲線：多腿組合（call／put／正股，long／short）在價列上的到期內在價值＋權利金淨額，附 breakeven 與 grid 掃描極值。純 numpy 無 I/O；v1 限同一到期日，`premium` 省略＝0（純內在價值、回傳標 `premium_source="intrinsic"`），不做理論權利金推算。錯誤回 `{"status": "error"}`。

- `legs`（list[dict]，必填）：非空腿列，每腿 `{type: 'call'|'put'|'stock', side: 'long'|'short', strike: float（stock 腿免）, expiry: 'YYYY-MM-DD'（stock 腿免）, premium?: float, quantity?: int=1}`；所有非 stock 腿必須同一 expiry；stock 腿 premium 欄位＝持股成本
- `underlying_price`（float，必填）：標的價（正數；語意為 TXO 標的期貨價，現金交割）
- `price_grid`（list[float]，選填）：自選評估價列（≥1 點）；省略時 strikes ±10% 展開 201 點
- 回傳：`points`（[{price, pnl}…]）、`breakevens`、`max_profit`／`max_loss`（grid 掃描極值，非理論未受界限極值）、`legs_normalized`、`premium_source`（"user"／"intrinsic"）、`underlying_price`

### options_implied_volatility

以 Black-76 模型由市場價格反解隱含波動率（IV；牛頓法＋二分保底、純 numpy 不引 scipy）。給定標的期貨價、履約價、到期日、無風利率與選擇權市場價，回解使模型理論價等於市場價的波動率 σ。無解（市場價超出可解區間）或欄位非法時回 `{"status": "error"}`。

- `market_price`（float，必填）：選擇權市場價（結算價或 close，正數）
- `futures_price`（float，必填）：標的期貨價（正數；TXO 用 TX 期指價）
- `strike`（float，必填）：履約價（正數）
- `expiry`（str，必填）：到期日，格式 ISO YYYY-MM-DD
- `rate`（float，預設 0.0175）：年化無風利率（預設 1.75%；可為 0 或負）
- `option_type`（str，預設 'call'）：'call' 或 'put'（別名 c/p/C/P/call/put）
- `as_of`（str，選填）：估價基準日 ISO YYYY-MM-DD（預設今日）
- 回傳：`implied_volatility`（小數，0.22＝22%）、`price_at_iv`（核對用理論價）與輸入快照

### options_greeks

計算 Black-76 選擇權希臘字母：delta（方向敏感度 ∂price/∂F）、gamma（∂²price/∂F²）、vega（每 1.00 波動敏感度，除以 100 得每 vol point）、theta（時間衰減，年化）＋理論價。純 numpy 解析式。

- `futures_price`（float，必填）：標的期貨價（正數）
- `strike`（float，必填）：履約價（正數）
- `expiry`（str，必填）：到期日 ISO YYYY-MM-DD
- `volatility`（float，必填）：年化波動率（小數，0.22＝22%；可由 options_implied_volatility 反解獲得）
- `rate`（float，預設 0.0175）：年化無風利率
- `option_type`（str，預設 'call'）：'call' 或 'put'
- `as_of`（str，選填）：估價基準日（預設今日）
- 回傳：`{status, delta, gamma, vega, theta, price, ...輸入快照}`

### options_iv_surface

對單日全履約價序列逐列反解 Black-76 隱含波動率，組出 IV 曲面摘要（ATM call/put IV、均值、open_interest 加權 IV、履約價區間、逐列 IV 與 delta）。無法反解或欄位缺漏的列跳過並計於 skipped；全數無法反解則回 error。

- `rows`（list[dict]，必填）：選擇權列，每列需含 `strike`、`option_type`（'call'/'put'）、`expiry`、市場價（`settlement_price` 優先、`close` 備援）；可帶 `open_interest`／`volume`／`option_id` 當標籤
- `futures_price`（float，必填）：標的期貨價（正數）
- `rate`（float，預設 0.0175）：年化無風利率（列內未指定時使用）
- `as_of`（str，選填）：估價基準日（預設今日）
- 回傳：`contracts`（逐列 IV）、`solved`／`skipped` 計數、`summary`（atm_call_iv／atm_put_iv／mean_iv／oi_weighted_iv／min·max_strike）

### options_iv_surface_live

`options_iv_surface` 的 live-fetch wrapper：自動取得標的期貨價與當日 TXO 報價列、再走同一條 IV 曲面管線。標的價 F 解析順序：顯式 `futures_price` → TAIFEX 結算價 → put-call parity 中位數。報價列以 FinMind `TaiwanOptionDaily`（dataset=TXO）為主來源，需 `FINMIND_API_TOKEN` 環境變數；FinMind 無列或 F 不可解時回 `{"status":"error"}`。

- `trade_date`（str，必填）：估價基準日 ISO 字串（YYYY-MM-DD）
- `contract_month`（str，選填）：契約 token，格式 `YYYYMM`（月選，第三個週三到期）、`YYYYMMW#`（週選，第 # 個週三；W3 不存在）、`YYYYMMF#`（週選，第 # 個週五）、或群組 `YYYYMMW`／`YYYYMMF`（該月全部週選系列）；例「202701」「202701W4」「202701F3」。預設取到期日嚴格晚於 `trade_date` 的最近月選（第三個週三到期）。TAIFEX 標的價一律以 YYYYMM 字首查詢（期貨為月選契約）；多系列時 provenance `expiry=null`、改附 `expiries` 串列
- `rate`（float，預設 0.0175）：年化無風利率
- `futures_price`（float，選填）：顯式標的期貨價（覆蓋 TAIFEX／parity 自動解析）
- 回傳：同 `options_iv_surface`（`contracts`／`solved`／`skipped`／`summary`）＋ provenance（資料源、contract、到期日（多系列時 null）、`expiries` 串列、F 及其來源）

## 10. 選股與技術分析（17 支）

選股器（看多／看空／自訂條件／供需／批次執行）、技術分析（MACD、RSI、支撐壓力、完整技術掃描、K 線型態偵測）、TA-Lib 指標引擎（選裝 `[indicators]` extra：型錄＋40 個策展函式計算；未安裝時不註冊）。


### get_stock_screener

依估值條件篩選（選股）上市／上櫃股票（最新交易日）：本益比區間、股價淨值比上限、殖利率下限， 可限定產業。條件填 0 代表不設限；設定本益比條件時，本益比為空（虧損）的公司會被排除。

- `market`（str，預設 'all'）：all＝上市+上櫃（預設）、listed＝上市、otc＝上櫃。可選值：all／listed／otc
- `industry`（str）：產業程式碼（選填，兩位數，例如 "24" 半導體、"28" 電子零元件、"17" 金融保險； 可由 get_company_profile 的「產業別」得知）
- `same_industry_as`（str）：股票代號（選填），限定為與該股同產業，例如 "2330"
- `pe_min`（float，預設 0）：本益比下限（0＝不設限）
- `pe_max`（float，預設 0）：本益比上限（0＝不設限）
- `pb_max`（float，預設 0）：股價淨值比上限（0＝不設限）
- `yield_min`（float，預設 0）：殖利率下限 %（0＝不設限），例如 5
- `sort_by`（str，預設 'yield'）：排序：yield（殖利率高→低，預設）、pe（本益比低→高）、pb（淨值比低→高）、 change（當日漲跌幅高→低）、volume（成交量大→小）。可選值：yield／pe／pb／change／volume
- `limit`（int，預設 30）：回傳筆數上限（預設 30，最多 500）
- `offset`（int，預設 0）：跳過前 N 筆（預設 0，搭配 limit 分頁）

### get_technical_indicators

計算上市或上櫃股票的技術指標（以最近約半年的日K計算，預設使用還原權息價避免除權息缺口乾擾）： 均線 MA5/10/20/60、KD(9,3,3)、RSI(14)、MACD(12,26,9)、布林通道(20,2)、成交量均量。

- `code`（str，必填）：股票代號，例如 "2330"、"6488"（自動判斷上市或上櫃）
- `adjusted`（bool，預設 True）：是否使用還原權息價（預設 True）
- `days`（int，預設 10）：列出最近幾個交易日的指標（預設 10，最多 60）

### screening_get_all

Latest snapshot across all three screens (each independently dated).

（無引數）

### screening_get_bearish

Top bearish screen results, newest snapshot only.

- `limit`（int，預設 20）
- `min_score`（?）

### screening_get_bullish

Top bullish-momentum screen results, newest snapshot only.

- `limit`（int，預設 20）
- `min_score`（?）

### screening_get_by_criteria

Latest bullish screen results filtered by arbitrary criteria (AND-ed).

- `min_momentum_score`（?）
- `min_volume`（?）
- `max_price`（?）
- `min_combined_score`（?）
- `limit`（int，預設 20）

### screening_get_supply_demand

Top supply/demand breakout screen results, newest snapshot only.

- `limit`（int，預設 20）
- `min_momentum_score`（?）

### screening_run_custom

Open custom-criteria screening: screen the universe against a caller-supplied filter over the 20-field catalog（技術面 13 欄、估値 3 欄、籌碼 4 欄），independent of the three built-in screens. Unknown fields return a Chinese suggestion. See `bawan/screening/custom_catalog.py` for fields/operators（<, <=, >, >=, ==, between）and units.

- `filter`（str，必填）：JSON 字串，頂層恰好一組 `all` 或 `any`，例 `{"all": [{"field": "close", "op": ">", "threshold": 100}]}`；between 用 `[lo, hi]`
- `symbols`（list[str]）：縮限股票池（選填，預設全本地 universe，超過上限截斷並在 `truncated`/`data_notes` 回報）

回傳 `{"status": "success", "filter_normalized", "universe_size", "matched", "results": [{"symbol", "name", "values"}], "truncated", "data_notes"}`；filter 非法時 `{"status": "error", "error": <中文原因>}`。

### screening_run_screens

Recompute one screen (or all three when `screen` is omitted) and persist it.

- `screen`（?）

### technical_detect_patterns

偵測 `ticker` 的 K 線型態（純 OHLC 規則、零 TA-Lib 依賴）。價格基準為 TWSE/TPEx
還原權息 adjusted bars（PriceHistoryAdapter seam），避免除權息日人為 gap 幹擾型態。
第一批型態集 14 種：單根 doji、hammer、hanging man、shooting star、marubozu；
雙根 bullish/bearish engulfing、bullish/bearish harami；三根 morning star、
evening star、three white soldiers、three black crows；另有 gap 跳空標記。
閾值集中於 `bawan/technical/patterns.py` 的 `THRESHOLDS`（doji 實體佔比 ≤ 0.10、
錘形影比 ≥ 2×實體、marubozu 實體佔比 ≥ 0.95、跳空 1% 等）。

- `ticker`（str，必填）：股票代號，例如 "2330"
- `start_date`（str）：視窗起始日（ISO，選填）；未填時為 `end_date` 往前 90 天
- `end_date`（str）：視窗結束日（ISO，選填，預設今天）
- `patterns`（list[str]）：限定偵測的型態子集（選填，預設全組）；未知名稱回錯誤

回傳 `{"status": "success", "ticker", "candles_scanned", "detections": [{"date", "pattern", "direction", "note"}, ...]}`（按日期排序；direction ∈ bullish／bearish／neutral）。

### technical_get_full_technical_analysis

Full technical analysis for `ticker`: trend, outlook, and every indicator.

- `ticker`（str，必填）
- `days`（?）

### technical_get_macd_analysis

MACD reading, signal label, and crossover state for `ticker`.

- `ticker`（str，必填）
- `fast_period`（?）
- `slow_period`（?）
- `signal_period`（?）
- `days`（?）

### technical_get_rsi_analysis

RSI reading and signal label for `ticker`.

- `ticker`（str，必填）
- `period`（?）
- `days`（?）

### technical_get_support_resistance

Observed low/high range for `ticker`, a support/resistance heuristic.

- `ticker`（str，必填）
- `days`（?）

### technical_indicator_info

TA-Lib 指標型錄（需 `[indicators]` extra 安裝；未安裝時本工具不註冊）：由
`talib.get_function_groups()` 驅動，回傳所有 TA-Lib 群組與函式，標註 bawan 策展計算
子集（40 個函式，含輸入／輸出／預設引數／最小 K 線暖機）與統一 ddof 政策。
BIAS（中文乖離率）無 TA-Lib 對應函式、不策展；MTM 由 `MOM` 涵蓋。

- `group`（str）：TA-Lib 函式群組名（選填，例如 "Momentum Indicators"，大小寫不敏感）

回傳 `{"status": "success", "talib_version", "ddof_policy", "curated_count", "groups", "functions"}`。

### technical_compute_indicator

在個股 OHLCV 歷史之上計算策展的 TA-Lib 指標（需 `[indicators]` 安裝）。`indicator` 為
TA-Lib 函式名（大小寫不敏感），例如 "RSI"、"BBANDS"、"STOCH"、"APO"、"PPO"、"OBV"、
"ATR"；只接受所選函式適用的引數（傳入不適用引數會報錯），開頭暖機 NaN 轉為 `null`
並標註 `first_valid`。

- `ticker`（str，必填）：股票代號，例如 "2330"
- `indicator`（str，必填）：TA-Lib 函式名
- `days`（int）：取樣 K 線根數（選填）
- `period`（int）：單週期函式的週期（如 RSI、ATR）
- `fastperiod`／`slowperiod`（int）：APO／PPO／ADOSC 族快慢週期
- `signalperiod`（int）：訊號週期
- `matype`（int）：移動平均型別（MA 族）
- `nbdevup`／`nbdevdn`（float）：BBANDS 標準偏差倍數

回傳 `{"status": "success", "ticker", "indicator", "params", "bar_count", "dates", "series", "first_valid"}`
（`series` 將各輸出名稱對應到與 `dates` 對齊的 float 陣列）。

### technical_resample

將個股日線 OHLCV 價格歷史重新取樣為週線或月末線（多時間框架分析）。每根聚合規則：Open＝首日開盤、High＝期間最高、Low＝期間最低、Close＝末日收盤、Volume＝期間總和；無交易日的工作期自動丟棄。

- `symbol`（str，必填）：股票代號，例如 "2330"
- `freq`（str）：聚合頻率，僅接受 "W"（週線）或 "ME"（月末）；其他別名（如 "M"）會報錯
- `start_date`（str）：起始日期 "YYYY-MM-DD"（選填，預設為 end_date 往前 `settings.default_days` 個日曆日）
- `end_date`（str）：結束日期 "YYYY-MM-DD"（選填，預設今天）

回傳 `{"status": "success", "symbol", "freq", "count", "bars": [{date, open, high, low, close, volume}, ...]}`（`symbol` 會轉大寫）；失敗回傳 `{"status": "error", "error": "..."}`。

## 11. 投資組合管理（31 支）

建立與管理投資組合：持倉、損益、再平衡、交易記錄（25 支，字首 portfolio_）。


### portfolio_add_position

Add (or average into) a position in `portfolio_name`.

- `ticker`（str，必填）
- `shares`（float，必填）
- `purchase_price`（float，必填）
- `purchase_date`（?）
- `notes`（?）
- `user_id`（str，預設 'default'）
- `portfolio_name`（str，預設 'My Portfolio'）

### portfolio_check_position_risk

Pre-trade risk check: current vs. projected portfolio risk if `shares` of `ticker` were added at `entry_price`.

- `ticker`（str，必填）
- `shares`（float，必填）
- `entry_price`（float，必填）
- `user_id`（str，預設 'default'）
- `portfolio_name`（str，預設 'My Portfolio'）

### portfolio_clear_portfolio

Remove every position from `portfolio_name`. Requires `confirm=True`.

- `confirm`（bool，預設 False）
- `user_id`（str，預設 'default'）
- `portfolio_name`（str，預設 'My Portfolio'）

### portfolio_compare_tickers

Side-by-side comparison of `tickers`, or of `portfolio_name`'s holdings when `tickers` is omitted (requires >= 2 holdings).

- `tickers`（?）
- `days`（?）
- `user_id`（str，預設 'default'）
- `portfolio_name`（str，預設 'My Portfolio'）

### portfolio_correlation_analysis

Correlation matrix and diversification metrics for `tickers`, or for `portfolio_name`'s holdings when `tickers` is omitted (requires >= 2 holdings).

- `tickers`（?）
- `days`（?）
- `user_id`（str，預設 'default'）
- `portfolio_name`（str，預設 'My Portfolio'）

### portfolio_get_my_portfolio

Full portfolio snapshot: every position plus live-priced metrics.

- `user_id`（str，預設 'default'）
- `portfolio_name`（str，預設 'My Portfolio'）

### portfolio_get_regime_adjusted_sizing

Position size scaled by the current SPY-detected market regime (bull = full risk, choppy/transitional = 75%, bear = 50%).

- `account_size`（float，必填）
- `entry_price`（float，必填）
- `stop_loss`（float，必填）
- `risk_pct`（float，預設 2.0）

### portfolio_get_risk_alerts

Current risk alerts for `portfolio_name`: sector concentration, oversized positions, and portfolio drawdown threshold breaches.

- `user_id`（str，預設 'default'）
- `portfolio_name`（str，預設 'My Portfolio'）

### portfolio_get_risk_dashboard

Full risk dashboard for `portfolio_name`: total value, sector concentration, parametric VaR (95/99), and total unrealized P&L.

- `user_id`（str，預設 'default'）
- `portfolio_name`（str，預設 'My Portfolio'）

### portfolio_get_strategy_performance

Strategy performance analytics. `compare=False` (default) returns win/loss/expectancy/profit-factor for a single `strategy_tag` (required). `compare=True` returns every strategy ranked by expectancy descending, absorbing legacy's separate `get_strategy_comparison` tool into this one via the flag -- `strategy_tag` is ignored in that mode.

- `strategy_tag`（?）
- `compare`（bool，預設 False）

### portfolio_journal_add_trade

Add an open trade to the journal. `entry_date` is an ISO 8601 date or datetime (for example `2026-03-15` or `2026-03-15T14:30:00Z`) for a trade made earlier; omit it to record the trade as entered now. Naive dates are UTC. Side is long or short (case-insensitive); prices and shares must be finite and positive. Unit prices retain subcent precision.

- `symbol`（str，必填）
- `side`（str，必填）
- `entry_price`（float，必填）
- `shares`（float，必填）
- `rationale`（?）
- `tags`（?）
- `notes`（?）
- `entry_date`（?）

### portfolio_journal_close_trade

Close an open trade by entry ID. PnL is computed automatically (long: exit-entry, short: entry-exit), multiplied by shares, then rounded to cents with ROUND_HALF_UP. Exit price must be finite and positive. Strategy performance is recomputed for every trade tag.

- `entry_id`（int，必填）
- `exit_price`（float，必填）
- `notes`（?）

### portfolio_journal_list_trades

List journal trades, optionally filtered by symbol, status (open/closed), or strategy tag. Newest entry date first.

- `symbol`（?）
- `status`（?）
- `strategy_tag`（?）
- `limit`（int，預設 50）

### portfolio_journal_review

Full detail for a single trade by ID, including the side-aware `pnl_pct` (only populated once the trade is closed). The trade's open/closed state is `trade_status`; `status` is the call's result.

- `entry_id`（int，必填）

### portfolio_optimize

以 PyPortfolioOpt 最佳化投資組合權重（需 `[portfolio-opt]` 選裝；long-only、權重和為 1）。`objective` 選項：`max_sharpe`（預設，最大 Sharpe）、`min_volatility`（最小變異數）、`efficient_risk`（目標波動率前沿點，需附 `target_volatility` 年化波動）、`hrp`（階層風險parity HRPOpt，不需逆協方差矩陣）。省略 `tickers` 時直接最佳化 `portfolio_name` 的持倉（≥ 2 檔）。

- `tickers`（list[str]）：股票代號清單（選填，預設用 `portfolio_name` 持倉）
- `objective`（str）：最佳化目標，`max_sharpe`（預設）／`min_volatility`／`efficient_risk`／`hrp`
- `start_date`／`end_date`（str）：價格歷史區間 "YYYY-MM-DD"（選填）
- `risk_free_rate`（float）：年化無風險利率（選填，預設 0.0）
- `target_volatility`（float）：目標年化波動（`objective="efficient_risk"` 時必填）
- `user_id`（str，預設 'default'）／`portfolio_name`（str，預設 'My Portfolio'）：要讀取持倉的組合

回傳 `{"status": "success", "objective", "weights": {ticker: weight}, "diagnostics", "resolved_tickers", "window": {start, end}}`；失敗回傳 `status: error` 與錯誤訊息。

### portfolio_price_alert_add

新增價格警示規則（**被動規則**——無主動推播；評估需搭配 `price_alert_check` 一次性掃描或排程掃描工作）。

- `symbol`（str，必填）：4 位數字股票代號，如 "2330"
- `condition_type`（str，必填）：封閉列舉 `price_above`／`price_below`／`change_pct_above`／`change_pct_below`／`volume_spike`
- `threshold`（float，必填）：門檻值。price_* 需正數；change_pct_* 允許負數（百分比）；volume_spike 需 >= 1（均量倍數）
- `note`（str）：備註（選填，最長 200 字）

回傳 `{"status": "success", "rule": {id, symbol, condition_type, threshold, enabled, note, created_at, updated_at}}`；輸入非法（symbol 非 4 位數字、condition_type 不在列舉、threshold 不合規則）回傳 `status: error`。

### portfolio_price_alert_remove

刪除一條價格警示規則。

- `rule_id`（str，必填）：`portfolio_price_alert_add` 回傳的 `rule.id`

回傳 `{"status": "success", "removed": true}`；找不到規則回傳 `status: error`。

### portfolio_price_alert_list

列出價格警示規則。

- `enabled_only`（bool，預設 false）：true 只列 enabled 的規則

回傳 `{"status": "success", "rules": [{id, symbol, condition_type, threshold, enabled, note, created_at, updated_at}, ...]}`。

### price_alert_check

一次性掃描所有 enabled 價格警示規則（**pull-based：僅在呼叫時評估，無主動推播**）。
每條規則依 `condition_type` 取現價／漲跌幅／成交量評估；命中寫入風險警報歷史
（`portfolio_risk_alerts_list` 可查，alert_type="price_alert"）。

無引數。回傳 `{"status": "success", "rules_checked": N, "hits": M, "results": [...], "notes": ["pull-based：僅在呼叫時評估，無主動推播"]}`；單檔評估失敗（停牌/無報價）記 skip 不中斷。
亦可經排程被動觸發：`scheduler_add_job` 註冊 `price_alert_scan` 工作（cron）即為 push 通道；
universe＝所有 enabled 規則（偏離設計稿處，使用者已核准）。

### portfolio_remove_position

Remove `shares` from `ticker` (or the entire position when omitted).

- `ticker`（str，必填）
- `shares`（?）
- `user_id`（str，預設 'default'）
- `portfolio_name`（str，預設 'My Portfolio'）

### portfolio_risk_adjusted_analysis

ATR-based position sizing/stop/target for `ticker`, plus an existing-position block if `portfolio_name` already holds it.

- `ticker`（str，必填）
- `risk_level`（float，預設 50.0）
- `user_id`（str，預設 'default'）
- `portfolio_name`（str，預設 'My Portfolio'）

### portfolio_risk_snapshot_save

Save a risk dashboard snapshot for a portfolio. Records current risk metrics (VaR, sector concentration, etc.) to local SQLite for historical tracking.

- `portfolio_id`（str，必填）：Portfolio identifier
- `dashboard`（RiskDashboard，必填）：Risk dashboard object from `portfolio_get_risk_dashboard`

回傳 UUID of the saved snapshot.

### portfolio_risk_alerts_list

List historical risk alerts for a portfolio. Alerts are generated when risk thresholds are exceeded (e.g., sector concentration > 30%).

- `portfolio_id`（str，必填）：Portfolio identifier
- `alert_type`（?）：Filter by alert type (e.g., "sector_concentration", "var_exceeded")
- `severity`（?）：Filter by severity ("warning" or "critical")
- `date_from`（?）：Start date filter (YYYY-MM-DD)
- `date_to`（?）：End date filter (YYYY-MM-DD)
- `unacked_only`（bool，預設 False）：Only return unacknowledged alerts
- `limit`（int，預設 50）：Maximum number of alerts to return

回傳 list of `RiskAlertRecord` objects with alert details and timestamps.

### portfolio_risk_alert_acknowledge

Acknowledge a specific risk alert. Acknowledged alerts are excluded from `unacked_only` filters.

- `alert_id`（uuid，必填）：Alert UUID to acknowledge
- `acknowledged_by`（str，必填）：Name/ID of the person acknowledging the alert

回傳 acknowledged `RiskAlertRecord` or None if alert not found.

### portfolio_get_historical_var

計算投資組合的歷史 VaR (Value at Risk)。使用百分位數法從實際報酬分佈計算，支援自訂時間視窗（日/週/月）。

- `market_data`（PortfolioMarketDataSource，必填）：市場資料來源
- `positions`（list[PositionPayload]，必填）：持倉清單
- `window`（str，預設 'month'）：計算視窗 'day'（1日）/'week'（5日）/'month'（21日）
- `confidence`（float，預設 0.95）：信心水平（0.95 = 95% VaR）

回傳 dict 包含：
- `var_amount`：VaR 金額（相對於組合總價值）
- `var_pct`：VaR 百分比
- `confidence`：使用的信心水平
- `window`：計算視窗
- `portfolio_value`：組合總價值

### portfolio_get_beta_exposure

計算投資組閤中每檔股票的 Beta 值和 Beta 暴露度。Beta 衡量相對於市場基準（TAIEX 或 SPY）的波動敏感度。

- `market_data`（PortfolioMarketDataSource，必填）：市場資料來源
- `positions`（list[PositionPayload]，必填）：持倉清單
- `benchmark`（str，預設 'TAIEX'）：基準指數 'TAIEX'（內建，免費）或 'SPY'（需 yfinance）

回傳 dict 包含：
- `portfolio_beta`：加權平均組合 Beta
- `exposures`：每檔股票的 Beta 暴露度清單，包含 ticker、beta、exposure_pct、weight
- `benchmark`：使用的基準指數
- `calculation_date`：計算日期

**注意**：SPY 基準需要安裝 yfinance 依賴（`uv sync --extra market_data`）；TAIEX 為預設且內建支援。

### portfolio_watchlist_add

Add a ticker symbol to an existing watchlist. Repeat calls for the same symbol add another entry rather than replacing it.

- `watchlist_id`（int，必填）
- `symbol`（str，必填）
- `notes`（?）

### portfolio_watchlist_brief

Intelligence brief for every symbol on a watchlist: notes, days on watchlist, and the current price via market_data.

- `watchlist_id`（int，必填）

### portfolio_watchlist_create

Create a new named watchlist for tracking ticker symbols. The name must be unique.

- `name`（str，必填）
- `description`（?）

### portfolio_watchlist_list

List saved watchlist IDs, names, and descriptions in creation order.

（無引數）

### portfolio_watchlist_remove

Remove a ticker symbol from a watchlist.

- `watchlist_id`（int，必填）
- `symbol`（str，必填）

## 12. 回測引擎（15 支）

策略回測：執行回測、績效指標、交易明細、引數調整（15 支，字首 backtesting_；含 HTML 圖表報告、訊號表匯出與選股×回測橋接）。`backtesting_backtest_portfolio` 預設 `mode="combined"` 聯合現金池模擬（向後不相容於舊版逐檔獨立回測）。


### backtesting_analyze_market_regimes

Analyze market regimes (bear/sideways/bull) for a symbol using ML methods.

- `symbol`（str，必填）
- `start_date`（?）
- `end_date`（?）
- `method`（str，預設 'hmm'）
- `n_regimes`（int，預設 3）
- `lookback_period`（int，預設 50）

### backtesting_backtest_portfolio

以同一策略回測多檔股票並聚合投資組合層級指標。

- `symbols`（list，必填）
- `strategy`（str，預設 'sma_cross'）
- `start_date`（?）
- `end_date`（?）
- `initial_capital`（float，預設 10000.0）
- `position_size`（float，預設 0.1）
- `fast_period`（?）
- `slow_period`（?）
- `period`（?）
- `mode`（str，預設 'combined'）：`combined`＝單一 joint vectorbt 模擬——所有 symbols 共享單一現金池，每筆進場以目前總權益的 `position_size` 部署（`cash_sharing=True`、`size_type="percent"`）；`total_return`/`sharpe`/`max_drawdown` 來自合併權益曲線，`per_symbol_trades` 為各股筆數。`independent`＝舊行為——各股以自身資金切片（`initial_capital * position_size`）獨立回測，`total_return`/`average_sharpe` 為逐股平均、`max_drawdown` 取最差（最負）的個別回撤而非聯合組合計算。其他 `mode` 值直接回錯誤 payload。注意：預設值已由舊版逐檔獨立模式改為 `combined`，向後不相容。

### backtesting_compare_strategies

Backtest multiple strategies on the same symbol and rank them.

- `symbol`（str，必填）
- `strategies`（?）
- `start_date`（?）
- `end_date`（?）

### backtesting_create_strategy_ensemble

Create and backtest a weighted ensemble of base strategies across multiple symbols.

- `symbols`（list，必填）
- `base_strategies`（?）
- `weighting_method`（str，預設 'performance'）
- `start_date`（?）
- `end_date`（?）
- `initial_capital`（float，預設 10000.0）

### backtesting_export_signals

匯出策略訊號時間序列（RD-Agent B2 移植）：每 bar 一筆 `{"ticker", "date", "value": 1.0|0.0}` record，供 `factor_ic`／`factor_quantile_returns`／`factor_turnover` 橋接評估。不執行回測、不寫入任何資料。

- `symbol`（str，必填）
- `strategy`（str，預設 'sma_cross'）
- `start_date`（?）、`end_date`（?）
- `fast_period`／`slow_period`／`period`／`oversold`／`overbought`／`signal_period`／`std_dev`／`lookback`／`threshold`／`z_score_threshold`／`breakout_factor`（?，依策略）

回傳 `{"status": "success", "records": [...], "record_count": N}`；`date` 格式 `YYYY-MM-DD`（帶連字號）；warmup 窗內 `value`＝0.0（float，非 NaN）；未知策略回 error dict。

### backtesting_from_screener

選股×回測橋接（P1 roadmap）：以選股器結果為 universe，逐檔執行指定策略回測並彙總績效。`screen` 選 universe：`bullish`／`bearish` 讀取最新持久化篩選快照；`custom` 以 `filters` 作為 ScreeningCriteria 套用——**同樣只讀最新快照，不會對即時行情重跑條件**。單檔回測失敗隔離（該檔標 error、其餘繼續）；快照早於 `start_date` 時附 warning。未知策略引數 key 回 error dict。

- `screen`（str，預設 'bullish'）：'bullish'／'bearish'／'custom'
- `filters`（dict，選填）：custom 模式的篩選條件（`min_momentum_score`／`min_volume`／`max_price`／`min_combined_score`）
- `strategy`（str，預設 'sma_cross'）、`strategy_params`（dict，選填：僅接受該策略模板＋回測 override 存在的 key）
- `start_date`／`end_date`（?）
- `max_symbols`（int，預設 20）：universe 上限；超出截斷並標 `truncated=true`

回傳 `{"status": "success", "universe": ["2330", ...], "results": [{"symbol", "status", "metrics"?, "error"?}, ...], "aggregate": {"count", "avg_total_return", "median_total_return", "win_rate", "avg_sharpe_ratio"}, "warnings": [...], "truncated": bool}`；universe 為空回 success＋提示。

### backtesting_generate_report

執行回測並寫入自包含 HTML 圖表報告（rtk A4 移植；plotly＋jinja2 模板，圖表資料不離開模組），回傳精簡統計＋路徑。

- 引數與 `backtesting_run_backtest` 完全相同（symbol 必填、strategy 預設 'sma_cross'、start/end/initial_capital 與各策略引數）
- `out_dir`（str，預設 "reports"）：報告輸出目錄；檔名含 timestamp＋策略＋symbol

回傳 `{"status": "success", "path": ..., "strategy": ..., "symbol": ..., "timestamp": ..., "stats": {...}}`；失敗回 error dict。

### backtesting_list_strategies

List every available rule-based strategy template with its default parameters.

（無引數）

### backtesting_monte_carlo_simulation

Bootstrap-resample a backtest's trades to estimate a return/drawdown distribution.

- `symbol`（str，必填）
- `strategy`（str，預設 'sma_cross'）
- `start_date`（?）
- `end_date`（?）
- `num_simulations`（int，預設 1000）
- `fast_period`（?）
- `slow_period`（?）
- `period`（?）

### backtesting_optimize_strategy

Grid-search a strategy's parameters (sma_cross, rsi, macd, bollinger, or momentum only).

- `symbol`（str，必填）
- `strategy`（str，預設 'sma_cross'）
- `start_date`（?）
- `end_date`（?）
- `optimization_metric`（str，預設 'sharpe_ratio'）
- `optimization_level`（str，預設 'medium'）
- `top_n`（int，預設 10）

### backtesting_parse_strategy

Parse a natural-language strategy description into a strategy type and parameters, using the configured BYOK LLM when available and degrading to zero-dependency keyword parsing otherwise (see `strategies.parser.StrategyParser.parse_with_llm`).

- `description`（str，必填）

### backtesting_run_backtest

Run a single-strategy backtest and return metrics, trades, and analysis.

- `symbol`（str，必填）
- `strategy`（str，預設 'sma_cross'）
- `start_date`（?）
- `end_date`（?）
- `initial_capital`（float，預設 10000.0）
- `fast_period`（?）
- `slow_period`（?）
- `period`（?）
- `oversold`（?）
- `overbought`（?）
- `signal_period`（?）
- `std_dev`（?）
- `lookback`（?）
- `threshold`（?）
- `z_score_threshold`（?）
- `breakout_factor`（?）

### backtesting_run_ml_strategy_backtest

Run a backtest using an ML-enhanced strategy (ml_predictor, adaptive, ensemble, or regime_aware).

- `symbol`（str，必填）
- `strategy_type`（str，預設 'ml_predictor'）
- `start_date`（?）
- `end_date`（?）
- `initial_capital`（float，預設 10000.0）
- `train_ratio`（float，預設 0.8）
- `model_type`（str，預設 'random_forest'）
- `n_estimators`（int，預設 100）
- `max_depth`（?）
- `learning_rate`（float，預設 0.01）
- `adaptation_method`（str，預設 'gradient'）

### backtesting_train_ml_predictor

Train a random-forest ML predictor model for trading signals.

- `symbol`（str，必填）
- `start_date`（?）
- `end_date`（?）
- `model_type`（str，預設 'random_forest'）
- `target_periods`（int，預設 5）
- `return_threshold`（float，預設 0.02）
- `n_estimators`（int，預設 100）
- `max_depth`（?）
- `min_samples_split`（int，預設 2）

### backtesting_walk_forward_analysis

Roll a strategy forward through repeated optimize/test windows to gauge robustness.

- `symbol`（str，必填）
- `strategy`（str，預設 'sma_cross'）
- `start_date`（?）
- `end_date`（?）
- `window_size`（int，預設 252）
- `step_size`（int，預設 63）

## 13. 研究報告（選裝）（3 支）

新聞與研究報告查詢（3 支，字首 research_；需選裝元件，未安裝時呼叫會報錯）。


### research_analyze_company

Run comprehensive research on a specific company.

- `symbol`（str，必填）：Stock ticker symbol.
- `include_competitive_analysis`（bool，預設 False）：Include competitive-analysis focus areas.
- `persona`（?）：Investor persona for analysis perspective.

### research_analyze_sentiment

Analyze market sentiment for a specific topic or sector.

- `topic`（str，必填）：Topic for sentiment analysis.
- `timeframe`（?）：Time frame for analysis.
- `persona`（?）：Investor persona.

### research_run_comprehensive

Run comprehensive web-search-backed research on a financial topic.

- `query`（str，必填）：Research query or topic.
- `persona`（?）：Investor persona (conservative, moderate, aggressive, day_trader).
- `research_scope`（?）：Research depth (basic, standard, comprehensive, exhaustive).
- `max_sources`（?）：Maximum sources to analyze.
- `timeframe`（?）：Time frame for search (1d, 1w, 1m, 3m).

## 14. 總經資料（twei 合併快取）（15 支）

7 個官方來源（央行 API、央行經研處月報、國發會、內政部、data.gov.tw 外匯利率、財政部關稅署、上市櫃自結盈餘）同步到本地 SQLite 快取，提供總經查詢與分析儀錶板。**日期一律 `YYYY-MM-DD`（帶連字號）**，與其餘工具的 `YYYYMMDD` 慣例不同。分析流程見 `bawan-macro-analysis.md`。

快取路徑由環境變數 `BAWAN_MACRO_DB` 設定（預設 `<bawan-mcp 根>/macro.db`）；`rows=0` 或資料過舊時先呼叫 `macro_sync`。

### macro_sync

同步指定來源（或不帶引數同步全部 7 源）到本地 SQLite 快取；滾動視窗來源（mol/bot/stocks）反覆同步可累積歷史。回傳各來源 status/rows/message。

- `sources`（list[str]，選填）：要同步的來源代號（cbc/securities/ndc/mol/bot/customs/stocks）；留空＝全部

### macro_sync_status

回報各來源最近一次同步時間、狀態與列數，用於確認資料 freshness。

（無引數）

### macro_search_indicators

以全文檢索（FTS）在指標目錄中搜尋代號與名稱，回傳候選指標清單。

- `query`（str，必填）：搜尋關鍵字（如「出口」「失業率」「COL00」）
- `limit`（int，預設 20）：回傳上限

### macro_describe_indicator

回傳單一指標的完整後設資料（source、code、名稱、單位、頻率、維度說明、起訖日期）。

- `source`（str，必填）：來源代號（cbc/securities/ndc/mol/bot/customs/stocks）
- `code`（str，必填）：指標代號（如 "EG43M01"、"COL00"、"出口總值(新臺幣千元)"）

### macro_get_series

取單一指標的觀測序列（含 dims 篩選）；燈號等文字序列（value 為 null）的圖文在 raw 欄。

- `source`（str，必填）：來源代號
- `code`（str，必填）：指標代號
- `start`（str，選填）：起始日期 `YYYY-MM-DD`（留空＝全部歷史）
- `end`（str，選填）：結束日期 `YYYY-MM-DD`
- `dims`（dict，選填）：維度篩選，如 `{"Table1": "美元USD/USD"}`；實際維度值先以 describe_indicator 確認
- `limit`（int，預設 1000）：回傳上限

### macro_compare

多序列對齊比較（同日期軸合併），回傳每個日期各序列的值（欄位名 `source:code`）。

- `series`（list[dict]，必填）：序列清單，每項 `{"source", "code", "dims"?}`
- `start`（str，選填）：起始日期 `YYYY-MM-DD`
- `end`（str，選填）：結束日期 `YYYY-MM-DD`

### macro_latest

取各指標最新一期觀測（可限縮來源），適合快速盤點目前水位。

- `source`（str，選填）：只看某來源（留空＝全部）
- `limit`（int，預設 50）：回傳上限

### macro_business_cycle

景氣迴圈儀錶板：NDC 燈號/分數、領先/同時/落後指標 mom/yoy，輸出 phase（expansion/peak_risk/recovery/contraction）與 signals 旗標。與 §1 `get_business_cycle_indicators`（即時 API 版）互補，日常分析以本工具為準。

（無引數）

### macro_export_momentum

出口動能儀錶板：出口/進口/出超 yoy、3 月滾動 yoy、歷史新高旗標、趨勢方向（customs 來源）。

（無引數）

### macro_term_structure

利率期限結構儀錶板：政策利率/五大銀行存放款/臺美利差等五大利率、長短利差、倒掛/壓縮旗標。

（無引數）

### macro_credit_conditions

信用條件儀錶板：放款/消費貸/建築貸/M1B/M2 年增率、放款−M2 gap、擴張/過熱旗標。

（無引數）

### macro_market_valuation

整體市場估值儀錶板：上市/上櫃 PE、PBR、ERP（歷史百分位）、市值/GDP、周轉率與估值旗標。

（無引數）

### macro_market_sentiment

大盤情緒儀錶板：融資餘額、成交值、股價、證券劃撥存款水位，risk-on/價量背離旗標。

（無引數）

### macro_global_environment

國際環境儀錶板：美/歐 GDP、CPI、出口年增（bot 來源，2022 起年頻）、臺美利差、USD/TWD 匯率。

（無引數）

### macro_derive

自訂派生計算（本地快取序列）：既有儀錶板覆蓋不到的計算（兩序列比值、滾動 z-score、自訂加權複合指標）。

- `legs`（list[dict]，必填）：序列來源，每項 `{"source","code","dims"?}` 或 `{"tool":<既有分析工具>,"series_key":<序列名>}`
- `op`（str，必填）：運算型別，yoy／mom／pct_rank／zscore／spread／ratio／composite
- `window`（int，選填）：滾動視窗筆數（yoy／mom／zscore／pct_rank 等適用）
- `weights`（dict，選填）：composite 專用 `{leg_label: weight}`
- `threshold`（float，選填）：composite 專用：偵測穿越的門檻值

---

## 15. 因子分析（3 支）

因子方法論逆向自 alphalens-reloaded（pandas/numpy 重寫、零執行期依賴）。三支工具共用 records 輸入契約：
`[{"ticker": "2330", "date": "2024-01-02", "value": 1.5}, ...]`（重複 (ticker, date) 保留最後一筆；
面板上限 50,000 cells，超限回 error payload）。價格向內由服務端向既有價格歷史快取取 Close；
無價格歷史的 ticker 跳過並記於 `skipped_tickers`，全部無價格時回 error payload。

### factor_ic

計算因子 IC（Information Coefficient）：逐日因子值與後 h 日報酬的截面 Spearman 相關，回傳序列與摘要統計。

- `records`（list[dict]，必填）：因子記錄，每筆 `{"ticker", "date", "value"}`
- `horizon`（int）：前視報酬天數（預設 5，須 ≥1）

回傳 `{"status": "success", "series": [{date, ic}, ...], "ic_mean", "ic_std", "icir", "t_stat", "coverage", "horizon", "window", "tickers", "skipped_tickers"}`（ic_std=0 或無有效日時 icir／t_stat 為 null）；失敗回傳 `{"status": "error", "error": "..."}`。

### factor_quantile_returns

因子分數量化前視報酬：逐日按因子值 rank-based 分桶（最低為 quantile 1），各桶前視報酬均值與 spread（最高桶 − 最低桶）。

- `records`（list[dict]，必填）：同 factor_ic
- `horizon`（int）：前視報酬天數（預設 5，須 ≥1）
- `n_quantiles`（int）：分數量數（預設 5，須 ≥2；有效觀察不足分數量數的日期跳過）

回傳 `{"status": "success", "quantile_returns": [{quantile, mean_return}, ...], "spread", "days", "horizon", "n_quantiles", "window", "tickers", "skipped_tickers"}`；失敗回傳 `{"status": "error", "error": "..."}`。

### factor_turnover

因子 turnover：相鄰 rebalance 期的截面 rank 自相關，turnover = 1 − autocorrelation。純因子統計、不取價格資料。

- `records`（list[dict]，必填）：同 factor_ic
- `periods`（int）：落後期數（預設 1，須 ≥1）

回傳 `{"status": "success", "rank_autocorrelation", "turnover", "periods", "window", "tickers"}`；失敗回傳 `{"status": "error", "error": "..."}`。

## 16. 排程（4 支）

行程內 cron 排程器（APScheduler BackgroundScheduler，選裝 extra `[scheduler]`；apscheduler 缺席時零註冊＋一行 warning，portfolio-opt 前例）。
核心在 `bawan/platform/scheduler.py`（infra；registry discovery 跳過 platform 包）；job registry 以 in-memory 為準
（JSON 快照／程式重啟還原列為延伸項）。task 白名單內建 `noop`，其餘經 `SchedulerService.register_task()`
註冊（僅同步 callable；async task 於註冊時拒絕，AsyncIOScheduler 列為延伸項）。

### scheduler_add_job

新增 cron job。

- `name`（str，必填）：job 唯一名稱（同名已存在回 error）
- `task`（str，必填）：白名單 task 名稱（內建 `noop`；未註冊回 error）
- `cron`（str，必填）：5 欄位 cron 表示式（分 時 日 月 週，如 `"0 2 * * *"`）
- `args`（dict，選填）：傳給 task 的 dict 引數

回傳 `{"status": "success", "job": {name, task, cron, args, status, last_run, last_error, run_count}}`；失敗回傳 `{"status": "error", "error": "..."}`。

### scheduler_list_jobs

列出所有排程 job（含狀態 scheduled/ok/error、last_run、last_error、run_count）。

回傳 `{"status": "success", "jobs": [...], "count": N}`；失敗回傳 `{"status": "error", "error": "..."}`。

### scheduler_remove_job

移除排程 job。

- `name`（str，必填）：job 名稱（不存在回 error）

回傳 `{"status": "success", "removed": name, "task": ...}`；失敗回傳 `{"status": "error", "error": "..."}`。

### scheduler_run_now

立即同步執行一次 job 的 task（不走排程時間表；成／敗都更新 job 狀態與 run_count）。

- `name`（str，必填）：job 名稱

回傳成功 `{"status": "success", "job": name, "result": ...}`；task 例外或 job 不存在 `{"status": "error", "error": "..."}`。

## 17. 研究迴圈（4 支）

RD-Agent 式研究迴圈的實驗 ledger（B1 移植）：假說登記→證據記錄→狀態推進。只讀寫本地 SQLite `bawan.db`，不讀任何外部資料源；always registered（無 extra gate）。

### research_loop_create_experiment

登記研究實驗。dedup 簽名＝`sha256(hypothesis|strategy|symbol|start|end|sorted params JSON)`；撞簽名回 `{"duplicate": true, "existing_id"}` 且不插入。

- `hypothesis`（str，必填）
- `strategy`（str，必填）
- `symbol`（str，必填）
- `start_date`／`end_date`（str，選填，預設空字串）
- `parameters`（dict，選填）

### research_loop_list_experiments

列出 ledger 實驗（最新優先），可依狀態與 symbol 過濾。

- `status`（str，選填）：proposed｜running｜completed｜abandoned
- `symbol`（str，選填）
- `limit`（int，預設 20）

回傳 `{"status": "success", "experiments": [...], "count": N}`。

### research_loop_update_experiment

推進實驗狀態生命週期；`notes` 給定時整體取代舊值。

- `experiment_id`（int，必填）
- `status`（str，必填）
- `notes`（str，選填）

實驗不存在回 `{"status": "error", "error": "experiment not found: N"}`。

### research_loop_record_finding

掛發現到實驗。

- `experiment_id`（int，必填）
- `kind`（str，必填）：hypothesis_test｜metric_observation｜factor_evaluation｜other
- `content`（str，必填）
- `metrics`（dict，選填）：結構化載荷（如 `{"ic": 0.03}`）

迴圈走法與 factor 橋配方見 `skills/bawan-research-loop.md`。

## 18. 法人預估共識（1 支）

Yahoo Finance quoteSummary 第三方彙總法人預估（非官方交換資料，僅供參考）。代號規則：直接給上市/上櫃代號（如 `2330`、`3529`），伺服器自動解析 `.TW`/`.TWO`；字母代號（如 `00713B`）原樣保留。Yahoo 限流較嚴，短時間多檔連發可能收到稍後再試的提示。

### get_analyst_consensus

查詢單檔股票的法人預估共識：分析師目標價（平均/中位數/最高/最低）、評等分佈（strong_buy/buy/hold/sell/strong_sell 人數字與均值）、分期 EPS 預估（當季/下季/今年/明年，含低標/高標/覆蓋人數）。

- `symbol`（str，必填）：股票代號（如 `"2330"`、`"00713B"`）

回傳繁體中文文字報告：公司代號、幣別、覆蓋分析師人數、評等分佈、目標價區間、現價、EPS 預估表，恆附來源標註（Yahoo Finance）與查詢時間。查無此代號回「Yahoo 查無此代號」提示；空白代號報 InvalidArgument。

## 19. 盤後日報編排（1 支）

一次組裝盤後快報的編排層工具：直接呼叫各官方資料源、平行抓取、單節失敗／超時隔離，適合盤後一鍵總覽。與各單項工具（第 1／3／4／5 分類）互補：單項工具給完整明細，本工具給輕量彙總＋前三強。

### post_market_briefing

組裝六節盤後日報：market_overview（發行量加權指數收盤）、institutional（三大法人買賣超全市場加總＋個股前三強）、credit（券資轉：資貸＋券資轉＋借券賣出加總）、block_trades（大宗交易）、news（MOPS 重大訊息頭條）、movers（注意股／處置股要點）。

- `date`（str，選填）：報告日，`YYYYMMDD` 或 `YYYY-MM-DD`；省略時取最近交易日（只查一次、未發布不回退）
- `focus`（list[str]，選填）：只跑選中節（可選值同六節名）；未知節名回錯誤

回傳頂層恆 `{"status": "success", "date": "YYYYMMDD", "sections": {...}}`；每節 `{"status": "success", "data": ..., "note": null}`，單節失敗／超時 `{"status": "error", "error": ...}`（不拖垮整體），未發布 `{"status": "success", "data": null, "note": "not_yet_published"}`（不算錯誤）。
