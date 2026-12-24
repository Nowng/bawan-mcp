# P2 規格討論筆記（2026-12-24）

來源：docs/review/2026-12-24-integrated-review.md §4 P2 五項（#6–#10）＋
docs/review/2026-12-24-bawan-gap-analysis.md。討論方式：逐項調查→提案→使用者裁示。
調查支撐：外部源查證（TWSE OpenAPI swagger 實查＋web 調查）＋內部 infra researcher delegate。

## 已裁示決定

### P2-6 分點/分支籌碼 — 裁示 (a)：Close as known boundary（零工量）
- 分點進出（個股×分點×每日）無免費官方源：TWSE 官方買賣日報表＝eshop 付費 NT$80,000/月且不得散佈；
  bsr.twse.com.tw 每檔驗證碼＋爬取違反條款；FinMind 無來源；付費第三方＝blave.org/CMoney datahub/twmarketdata。
- 分點主檔已在 repo：`bawan/market_data/market/broker.py:56` get_broker_branch_info（OpenData_BRK02）。
- 法人面已覆蓋（T86 三大法人＋chips domain）。
- 行動：不建成交資料管線；在 FEATURE-MAP/邊界檔案記錄為已知邊界（P3 待遇）。
  若未來方向改變（願意付費買源）再重開——屆時主檔對映層已現成。

### P2-7 價格警示 — 裁示：推薦套餐全案透過（2026-12-24 討論）
- v1 範圍：只做 `price_alert_check`；閾值三類＝價格上穿/下穿、日漲跌幅 ±%、成交量突增（倍數）。
- `event_watch_check` 延後（事件偵測是淨新系統＋事件定義屬產品決策，不混入 v1）。
- 觸發語義：一次性 one-shot——命中→寫 alert 歷史（複用 pf_risk_alerts 每日去重＋留痕模式，
  portfolio/data.py:125-150）→同日不重複；次日再命中算新觸發。不做持續型。
- 評估通道兩條並存：(1) 按需＝price_alert_check 工具掃描一次回傳當前觸發列表；
  (2) 排程＝sync 適配的 scheduler job 定期掃描＋落庫（注意 scheduler 限制：register_task 僅 sync、
  in-memory registry 重啟丟失、APScheduler 5-field cron）。
- 掃描引擎參考 portfolio_watchlist_brief 即時報價模式（Semaphore 4 併發）。
- 誠實邊界：bawan 無法主動推播（MCP pull-based，push 需宿主通道）——寫進工具描述＋邊界檔案。

### P2-8 加值基本面模型 — 裁示：推薦套餐全案透過（2026-12-24 討論）
- 兩個都做，純計算、零新資料源。
- 本益比河流圖（get_pe_river_chart 之類）：BWIBBU_d 日估值（sources/twse/bwibbu_d.py:22）＋價格歷史；
  預設回溯 3 年→分位帶 5/25/50/75/95 percentile→當前價格落帶＋判定（偏低/合理/偏高）；
  回傳結構化資料，視覺化由宿主渲染；實作第一步＝實測 BWIBBU_d 歷史深度（spike），
  深度不足 fallback＝MOPS EPS 歷史＋價格重算。最大未知數，列 spike。
- 財報健檢評分（get_company_health_check 之類）：規則式評分，對齊現有 prompt rubric 五維度
  （company_fundamental_healthcheck_prompt.py：獲利能力/成長性/財務結構/配息政策/公司治理），
  每維回分明細＋準則行，不做黑箱總分；技術注意：現有 MOPS 工具輸出為字串→需建數值解析層
  （或新數值 API），主要工量所在。
- 範圍：上市＋上櫃（與 get_stock_screener 一致；上櫃估值資料較薄，回傳標註資料質量）。

### P2-9 自訂選股 open criteria — 裁示：推薦套餐全案透過（2026-12-24 討論）
- 開放程度：策展欄位目錄＋JSON 條件，不是 DSL。
- 介面：新工具 screening_run_custom（名可議），JSON 條件 {"all"/"any": [{field, op, threshold}]}，
  all/any 一層巢狀；不做表示式語言、不做自定義函式。
- 欄位目錄 v1 ≈ 20–30 欄，三來源接線：技術面（scr_results 快照 indicators/flags：SMA/RSI/MACD/
  ATR/成交量，frame_indicators 現成）、估值面（PER/PBR/殖利率：BWIBBU_d＋value_tools）、
  籌碼面（外資/投信買賣超 T86、融資融券增減 MI_MARGN/TWT93U）；目錄大小＝能便宜接上的欄位數，
  每欄 data wiring 是工量主體。
- 移植契約紅線：screens.py 評分規則（maverick 逐字移植 do-not-reformat）、ScreeningCriteria 4 欄、
  ScreenName 封閉 Literal 全部不動；custom 層獨立：新欄位目錄模組＋新工具＋（如需持久化）獨立表，
  不汙染 scr_results。
- 兩條邊界：value_tools 選股維持獨立 API（FEATURE-MAP §E 2026-12-12 裁示，custom 層不合並只引用
  欄位）；universe 沿用 universe_max=200 上限機制。

### P2-10 全球行情 — 裁示：維持 A8 不採用（2026-12-24）
- 全球/美股行情超出 bawan 網域（FEATURE-MAP A8）；唯一例外＝get_analyst_consensus（僅 TW tickers）。
- 邊界檔案記錄「產品決策：全球行情超出範圍，重啟條件＝使用者明確表態」；yfinance 基礎可重啟。

### 實施優先序 — 裁示：#8 → #7 → #9（2026-12-24）
- #8 先做：S–M 最小、零新 infra；BWIBBU_d 歷史深度 spike 先撞，估值數值層餵給 #9 欄位目錄。
- #7 中間：M 工量、infra 現成，與 #8 無依賴。
- #9 最後：20–30 欄 wiring 是工量主體，複用 #8 估值數值層＋#7 期間接好的籌碼源。

## 討論狀態：已收尾
正式設計檔案＝docs/design/2026-12-24-p2-roadmap-design.md；下一步＝使用者審設計→writing-plans。

## 調查關鍵事實（delegate＋自查彙總）
- 內部 infra：watchlist（portfolio 域 SQLite CRUD，無條件欄位）、pf_risk_alerts 每日去重＋歷史留痕模式
  （portfolio/data.py:125-150）、portfolio_watchlist_brief 即時報價掃描（Semaphore 4）、
  scheduler（platform/scheduler.py：APScheduler BackgroundScheduler、register_task 僅 sync、
  in-memory registry 重啟丟失、add_job 5-field cron；4 工具；尚無 domain task 註冊）。
- #8 原料：BWIBBU_d 日估值源（sources/twse/bwibbu_d.py:22）、screening/value_tools.py
  （get_stock_screener/get_industry_peers）、MOPS 三表＋月營收＋股利工具、get_analyst_consensus；
  財報健檢已有 prompt 模板五維度（company_fundamental_healthcheck_prompt.py：獲利能力/成長性/
  財務結構/配息政策/公司治理）＝計算版評分可對齊；repo 現無任何歷史估值帶/複合評分計算。
- #9 現狀：ScreeningCriteria 僅 4 欄（min_momentum_score/min_volume/max_price/min_combined_score，
  screening/types.py:44-48）；read_by_criteria 過濾最新持久化快照（scr_results 表，indicators/flags
  自由 JSON 欄）；ScreenName 封閉 Literal；rubric 自 maverick 逐字移植（do-not-reformat 契約）；
  value_tools 與 momentum 兩套獨立 API（FEATURE-MAP §E 2026-12-12 裁示）。
- 跨域：新域套件須 registry.py SOURCE_TAGS 加條目（否則 LookupError fail-fast）；
  無全域工具計數測試＝逐模組 EXPECTED_TOOLS 契約測試＋檔案端追蹤（FEATURE-MAP §P）。
- P3 已知邊界（gap-analysis）：Tick/分時、價位量分佈、公式 DSL（建議 playbook recipe 取代）、
  社群輿情、視覺化由宿主渲染。