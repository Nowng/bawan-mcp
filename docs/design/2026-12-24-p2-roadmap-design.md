# P2 路線設計：加值模型、警示、開放選股（2026-12-24）

> 來源：`docs/review/2026-12-24-integrated-review.md` §4 P2 清單（#6–#10）＋
> `docs/review/2026-12-24-bawan-gap-analysis.md`。
> 討論過程記錄＝`docs/design/2026-12-24-p2-discussion-notes.md`。
> 使用者裁示（2026-12-24 討論）：#6 close as boundary（零工量）；#7 推薦套餐全案；
> #8 推薦套餐全案；#9 推薦套餐全案；#10 維持不採用；優先序 #8→#7→#9。

## 意圖與為什麼

P1 補上了盤後「最后一公里」编排層；P2 補的是**加值分析能力**：把既有原料
（BWIBBU_d 估值、MOPS 財報、技術指標快照、T86/券資轉籌碼）組合成主流付費軟體
（轟天雷/威達/XQ/CMoney）的中間地帶功能——本益比河流圖、財報健檢評分、
價格警示、開放條件選股。三項全部長在現有模組之上，**零新資料源、零新重依賴**；
兩項數據缺口（分點成交、全球行情）裁示為產品邊界，記錄重啟條件。

## 目標／非目標

**目標**
1. `get_pe_river_chart`：個股本益比河流圖（歷史 PER 分位帶＋当前價格落帶判定）。
2. `get_company_health_check`：規則式財報健檢評分（五維度對齊既有 prompt rubric）。
3. `price_alert_check`：watchlist 價格/漲跌幅/量增閾值警示（one-shot＋歷史留痕＋排程掃描）。
4. `screening_run_custom`：策展欄位目錄＋JSON 條件選股（獨立於現有封閉 rubric）。

**非目標（裁示記錄）**
- 分點/分支成交資料管線：無免費官方源（TWSE 官方＝eshop 付費 NT$80,000/月且不得散布；
  bsr 每檔驗證碼＋爬取違反條款；FinMind 無源）。分點主檔已现成
  （`bawan/market_data/market/broker.py:56` `get_broker_branch_info`，OpenData_BRK02）。
  **close as known boundary**；重開條件＝使用者明確表態願意付費買源。
- 全球行情：FEATURE-MAP A8 已裁示不採用（不在 bawan 網域）；唯一例外
  `get_analyst_consensus`（僅 TW tickers）。**維持不採用**；重開條件＝使用者明確表態
  （yfinance 基礎可重啟）。
- `event_watch_check`（事件警示）：淨新系統＋事件定義屬產品決策，不進 P2 v1；
  列 future work（`sources/mops/major_news.py` 資料源已现成）。
- 公式 DSL／自訂函式：P3 級工量；gap-analysis 建議以 playbook recipe 取代，不做。
- 視覺化渲染：bawan 回傳結構化資料，圖表由宿主渲染（P3 既有邊界慣例）。
- 主動推播：MCP pull-based，bawan 無法主動推送；警示只能落庫＋宿主輪詢讀取，
  此邊界寫進工具描述與边界文件。

## 全局約束（builder 必須遵守）

- **移植契約紅線**：`bawan/screening/screens.py` 評分規則是 maverick 逐字移植
  （模組頭 do-not-reformat 契約）、`ScreeningCriteria`（screening/types.py:44-48，4 欄）、
  `ScreenName` 封閉 Literal——全部**不动**。custom 層、警示層、估值層都走獨立新模組。
- **FEATURE-MAP §E 裁示（2026-12-12）**：value_tools 選股與 momentum screening 是兩套
  獨立 API；新 custom 層不合并，只引用欄位。
- 新網域套件（若建）：`bawan/platform/registry.py` SOURCE_TAGS 必須加條目，
  否則 `source_tags()` LookupError fail-fast。优先落既有網域（估値/river→
  market_data 或 screening 邻近層；警示→portfolio）。
- 工具慣例（P1 已立）：回 dict；例外轉 `{"status":"error","error":str(exc)}`；
  read-only annotations 三 hint；`register(registrar)` 走 ToolRegistrar。
- 測試慣例：逐模組 EXPECTED_TOOLS 契約測試＋`tests/macro/test_tools_registration.py`
  計數斷言逐 Task +1＋FEATURE-MAP §P 文件端追蹤。ruff line-length 100；
  pytest asyncio_mode="auto"；lint-imports 契約全綠（tests/backtest/test_layers.py
  需 PATH 含 .venv/bin）。
- 排程限制（platform/scheduler.py）：`register_task` 仅 sync callable（async 需 sync
  適配）；registry in-memory（重啟丢 job，接受——警示掃描可由按需工具補）；
  `add_job` 5-field cron、misfire_grace_time=300、coalesce、max_instances=1。

## 項目 1（先做）：加值基本面模型 — P2-8

### 1a. 本益比河流圖 `get_pe_river_chart`（名字可議）
- **Spike（實作第一步）**：實測 BWIBBU_d 日估值源（`bawan/sources/twse/bwibbu_d.py:22`，
  `/rwd/zh/afterTrading/BWIBBU_d`）的歷史深度（可回溯几年）。深度決定預設回溯區間。
- 演算法：取歷史 PER 序列（預設回溯 3 年，spike 結果可改）＋價格歷史
  → 分位帶 5/25/50/75/95 percentile（河流圖標準画法）→ 当前價格落帶判定
  （相對歷史偏低/合理/偏高）。
- fallback（spike 深度不足時）：MOPS EPS 歷史＋價格重算 PER 序列。
- 回傳：結構化資料（日期×頻寬值序列＋当前落帶＋判定），宿主負責渲染。
- 範圍：上市＋上櫃；上櫃估值資料較薄→回傳標註資料品質。

### 1b. 財報健檢評分 `get_company_health_check`（名字可議）
- 規則式評分，**五維度對齊既有 prompt rubric**
  （`bawan/prompts/company_fundamental_healthcheck_prompt.py`：獲利能力/成長性/
  財務結構/配息政策/公司治理）——計算版與 prompt 版同源，不另发明維度。
- 每維度回分明細＋準則行（例：營收成長率、毛利率趨勢、負債比、利息涵蓋、
  股利政策穩定度、董監持股異動）；**不做黑箱總分**（總分可加但準則必須全公開）。
- 技術注意：现有 MOPS 工具輸出為字串→需建**數值解析層**（或新數值 API），
  這是本項主要工量。原料：MOPS 三表（sources/mops/financial_statements.py:67）、
  月營收、股利、insiders。
- 範圍：上市＋上櫃，同 1a。

## 項目 2（中間）：價格警示 — P2-7

### `price_alert_check`＋警示規則管理
- **範圍**：v1 僅價格警示三類閾值——價格上穿/下穿、日漲跌幅（±%）、
  成交量突增（倍數）。事件警示（event_watch_check）明确延後。
- **規則存儲**：watchlist_items 現在無條件欄位→建獨立新表（建議
  `pf_price_alert_rules`：watchlist_id/symbol、condition type、threshold、enabled；
  细节留 builder）。**不扩展现有 watchlist schema**（移植面最小）。
- **掃描引擎**：参考 `portfolio_watchlist_brief` 即時報價模式
  （service_watchlist.py，Semaphore 4 并发）；universe＝watchlist 項目。
- **觸發語意（裁示）**：one-shot——命中→寫 alert 歷史（复用 `pf_risk_alerts`
  每日去重＋留痕模式，portfolio/data.py:125-150）→同日不重複；次日再命中算新觸發。
  不做持续型。
- **評估通道兩条并存（裁示）**：
  1. 按需＝`price_alert_check` 工具扫描一次回传当前触发列表；
  2. 排程＝sync 適配的 scheduler job 定期扫描＋落庫（注意 scheduler 限制見全局約束；
     重啟丢 job 可接受，按需通道補位）。
- **诚实邊界**：無法主動推播（MCP pull-based）——寫進工具描述＋边界文件。

## 項目 3（最後）：開放條件選股 — P2-9

### `screening_run_custom`（名字可議）
- **接口形態（裁示）**：策展欄位目錄＋JSON 條件，**不是 DSL**：
  ```json
  {"all": [{"field": "rsi_14", "op": "<", "threshold": 30},
           {"field": "per", "op": "between", "threshold": [8, 15]},
           {"field": "foreign_net_5d", "op": ">", "threshold": 0}]}
  ```
  `all`/`any` 一層巢狀；op 集合（<、<=、>、>=、between、==）留 builder 定案。
- **欄位目錄 v1 ≈ 20–30 欄**，三來源接線（每欄 data wiring 是工量主體，不是接口）：
  - 技術面：`scr_results` 快照 indicators/flags（SMA/RSI/MACD/ATR/成交量，
    `bawan.technical.frame_indicators` 现成）；
  - 估値面：PER/PBR/殖利率（BWIBBU_d＋`bawan/screening/value_tools.py` 已算好；
    可复用項目 1 的估值數值層）；
  - 籌碼面：外資/投信买卖超（T86）、融資融券增減（MI_MARGN/TWT93U）。
- **獨立性**：custom 層＝新欄位目錄模組＋新工具＋（如需持久化）獨立表；
  不动 screens.py/ScreeningCriteria/ScreenName；**不污染 scr_results**。
- **既有機制沿用**：universe 上限 `universe_max=200`（screening/config.py）；
  value_tools 选股维持独立 API（§E 裁示），custom 層只引用欄位不自動合并。

## 實作順序與依賴（裁示）

1. **項目 1（#8）**：先做——S–M 最小、零新 infra；BWIBBU_d spike 先撞（不確定性
   早暴露，estimate 才准）；估值數值層直接喂項目 3 欄位目錄。
2. **項目 2（#7）**：中間——M 工量、infra 现成（watchlist/scheduler/pf_risk_alerts
   模式），與項目 1 無依賴，插在中間不阻塞。
3. **項目 3（#9）**：最後——20–30 欄 wiring 是工量主體，放最後可复用項目 1 估值
   數值層＋項目 2 期间接好的籌碼源，避免重复接线。

依賴圖：項目1 估值層 → 項目3 估値欄位；項目2 與 1 无依赖；項目3 籌碼欄位可借
項目2 期間的接線经验（非硬依赖）。

## 留给 builder 的决定

- BWIBBU_d spike 结果决定河流圖回溯年数（3 年为预设）与是否走 EPS fallback。
- 健检五維度的具体权重与准则阈值（对齐 prompt rubric 精神，数字可审）。
- 警示规则表 schema 细节（建议 pf_price_alert_rules，欄位可调整）。
- 欄位目錄最终清单（20–30 欄內取能便宜接上的）与 op 集合。
- 工具最终命名（get_pe_river_chart/get_company_health_check/price_alert_check/
  screening_run_custom 均为暂定）。
- 新模块落域（既有网域 vs 新网域；若新网域记得 SOURCE_TAGS）。

## 裁示清單（使用者，2026-12-24 討論）

| # | 议题 | 裁示 |
|---|------|------|
| P2-6 | 分點資料源 | (a) close as known boundary，零工量（主档工具已现成）；重開＝願付費買源 |
| P2-7 | 警示 v1 | 推薦套餐全案：僅 price_alert_check 三类阈值；one-shot；按需＋排程两通道；事件警示延後；无推播诚实边界 |
| P2-8 | 河流圖＋健检 | 推薦套餐全案：两个都做；BWIBBU_d spike 先；健检对齐 prompt 五维度；上市＋上櫃 |
| P2-9 | open criteria | 推薦套餐全案：策展目录＋JSON 条件（非 DSL）；移植契约红线全守；独立层不污染 scr_results |
| P2-10 | 全球行情 | 维持 FEATURE-MAP A8 不采用；重開＝使用者明确表态 |
| 序 | 实作优先序 | #8 → #7 → #9 |