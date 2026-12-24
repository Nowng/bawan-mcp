# bawan ← parallel-rtk 整合設計 — 工具整合 ＋ RD-Agent 研究迴圈（＋ qlib 處置提案）

日期：2026-12-22  狀態：**已核准（design gate passed）→已執行**（2026-12-22 Task 1–6 全數完成；ledger：../../../docs/design/2026-12-22-bawan-rtk-integration-ledger.md）— 7 工具判定表核准（m01402 提交 → m01403「審核透過」）；
RD-Agent 範圍（§3）與 qlib 處置（§4）經使用者確認「A+B 照設計做」（m01530，2026-12-22）。
上游：`parallel-rtk` repo（Phase 3 完成：151 tests green、HEAD `c86831a`、README/skills 已更新）、
researcher 報告全文 `/tmp/acp-delegate/del_mxym4k8t_8sjo.out`（整合衝突面）與 `del_mxym4k8u_1gnl.out`（RD-Agent 可行性）、
使用者原始構想 m01257（整合成大套件＋RD-Agent＋qlib 三問）、m01403（審核透過＋落點指示）。

---

## 0. 意圖與 why

使用者構想（m01257）：把 parallel-rtk（rtk：Phase 3 逆向工程產物，獨立 repo、151 tests、7 支 MCP 工具）
整合進 bawan source tree 變成一個大套件；在 bawan 加 RD-Agent 功能（使用者透過 pi-rust 下 prompt 啟動量化研究迴圈）；
在 bawan 裡 import qlib 直接使用。三個審查問題：

1. **整合後對 bawan 原有 MCP tool 有衝突嗎？** — 有重疊、無破壞：rtk 的 `get_price_data`/`run_backtest`/`sweep_params`
   與 bawan 既有工具（`market_data_get_price_history*`、`backtesting_run_backtest`、`backtesting_optimize_strategy`）
   同名不同實；bawan 版本在資料層（md_* schema＋快取）、引擎（20 指標 vectorbt）、網格搜尋（3-tier＋top_n）全面佔優。
   真衝突面＝工具命名（rtk 若原樣掛上會撞名）→ 處置＝不搬 rtk server.py，工具全數以 bawan 命名慣例重新落地。
2. **RD-Agent 迴圈可行嗎？** — 可行。必建三件（researcher B 結論）：experiment ledger（server 端持久化）、
   迴圈 prompt＋playbook、signal→factor 匯出＋dedup。bawan 已有 factor 三工具（`factor_ic`/`factor_quantile_returns`/
   `factor_turnover`，吃 `[{ticker,date,value}]` records）與 backtest 全鏈，迴圈缺的只是「實驗記憶」與「指令碼」。
3. **RD-Agent 提供哪些 MCP 工具給 LLM？** — 迴圈工具面＝既有 254 支（market_data/backtest/factor/technical）
   ＋本設計新增：ledger 4 支＋`backtesting_export_signals` 1 支＋`backtesting_generate_report` 1 支＋`market_data_list_symbols` 1 支。

落點（m01403）：所有設計／規格／程式碼／skills 檔案放進 bawan source tree —
設計檔案＝`stock/bawan/`（本檔案）；程式碼／測試／skills＝`stock/bawan-mcp/`（git repo，慣例直接 commit master）。
parallel-rtk repo 保留為檔案庫（archive），不搬移、不刪除；本設計以其路徑為移植參照。

---

## 1. 判定表（已核准，m01402 → m01403）

| # | rtk 工具 | 處置 | 落地方式 |
|---|---------|------|---------|
| ① | `list_symbols` | ✅ 原樣整合新增 | `market_data_list_symbols`（移植 rtk SQL 到 bawan schema；資訊量勝 bawan 內部 `universe.list_symbols`——後者只回 `list[str]`，是 screening 專用 seam） |
| ② | `get_price_data` | ❌ 放棄 | bawan `market_data_get_price_history*` 更強（快取、交易日感知、批次） |
| ③ | `list_strategies` | 🔀 合併 | 保留 bawan `backtesting_list_strategies`（12 模板 > rtk 8）；增強＝加可選 `strategy_name` 過濾引數 |
| ④ | `describe_strategy` | ❌ 放棄（獨立工具） | 資訊重疊；增強 ③ 的過濾引數即覆蓋其用途 |
| ⑤ | `run_backtest` | ❌ 放棄 | bawan vectorbt 引擎（20 指標＋analysis）佔優 |
| ⑥ | `sweep_params` | 🔀 合併 | 保留 bawan `backtesting_optimize_strategy`（3-tier grid＋top_n） |
| ⑦ | —（rtk 內部能力） | ✅ 移植 | `backtesting_generate_report`（report.py → Plotly HTML；jinja2 依賴） |

**增強清單**：＋2 策略模板 `stochastic_cross`、`bbands_breakout`（含 optimization_ranges，使 `optimize_strategy`
網格覆蓋從 5 組 rule-based 策略擴到 7 組）；`list_strategies` 加 `strategy_name` 過濾引數。
**放棄不搬**：rtk 的 `engine.py`、`data.py` 直接讀取層、`sweep.py`、`server.py`。
**依賴**：僅 jinja2（plotly 已在 `[backtesting]` extra 經 vectorbt 傳遞）。

---

## 2. Scope A — rtk 工具整合（已核准範圍）

### A1. `market_data_list_symbols`（新工具）

- **落點**：`bawan/market_data/history/symbols.py`（history 群組；lazy wiring 沿 `price_history.py`／`history/__init__.py`
  Phase 1b 模式——函式本體內部 import，package 級零 DB/網路接觸）。
- **移植源**：rtk `data.py` `list_symbols` SQL —
  `SELECT s.symbol, s.company_name, MIN(b.date) AS first_date, MAX(b.date) AS last_date, COUNT(b.id) AS bar_count
  FROM md_stocks s JOIN md_price_bars b ON b.stock_id = s.id GROUP BY s.id, s.symbol, s.company_name ORDER BY s.symbol`。
  bawan schema 同構（`universe.py` 的 `MD_STOCKS` seam 佐證 md_stocks 欄位）。
- **契約**：async tool、`{"status":"error","error":...}` dict（maverick tool contract）、`read_only_hint=True`；
  回傳 `[{symbol, company_name, first_date, last_date, bar_count}, ...]`＋`record_count`。
- **註冊**：`history/__init__.py` `register_tools` 加一行 wire（沿用 `get_platform_settings` → `create_engine_from_settings` 模式）。
- **SOURCE_TAGS**：`bawan.market_data` 最長字首已覆蓋 `bawan.market_data.history.symbols` — registry 零改動。

### A2. ＋2 策略模板（`stochastic_cross`、`bbands_breakout`）

- **templates.py**：`STRATEGY_TEMPLATES` 加兩鍵，欄位對齊現有 12 鍵（name/description/parameters/optimization_ranges/code）：
  - `stochastic_cross`：parameters `k_window=14, d_window=3, oversold=20.0, overbought=80.0`；
    ranges `k_window=[10,14,20]`、`d_window=[3,5]`、`oversold=[15,20,25,30]`、`overbought=[70,75,80,85]`。
  - `bbands_breakout`：parameters `window=20, alpha=2.0`；ranges `window=[10,15,20,30]`、`alpha=[1.5,2.0,2.5]`。
  - code 欄位語義＝vectorbt 表示式註解字串（對齊 `sma_cross` 等現有寫法；`online_learning` 等描述性註解先例存在）。
- **signals.py**：dispatch 加兩分支，語義 verbatim port rtk（`strategies.py:133-200`）：
  - S3 `bbands_breakout`：close > upper band → long；close 回落 < middle band → flat（hold-state，無 lookahead）。
  - S7 `stochastic_cross`：%K 上穿 %D 且 %K < oversold → long；%K 下穿 %D 且 %K > overbought → flat（hold-state）。
    %K = 100·(close − roll_min(low, k_window)) / (roll_max(high, k_window) − roll_min(low, k_window))，min_periods=window；
    %D = MA(%K, d_window)（rtk `indicators.py:225` M4-031 語義）。
  - helper 風格對齊 signals.py 現有 `generate_signals` 分支（回傳 tuple[Series, Series] entries/exits）。
- **service.py**：`list_strategies` 的 `categories` 硬編碼 dict 加對映 —
  `stochastic_cross → mean_reversion`、`bbands_breakout → trend_following`。
- **parser.py（最小改動）**：`StrategyParser` 加 "stochastic"/"bbands breakout" 關鍵字分支；
  若 `validate_strategy` 以 templates 為準則零改動（實作者確認，見 §8）。

### A3. `list_strategies` 加 `strategy_name` 過濾引數

- `service.list_strategies(strategy_name: str | None = None)`：None＝全量（向後相容）；有值＝只回該策略的
  catalog entry（找不到回空 dict＋既有 total_count 語義不變或 error dict——實作者對齊現有錯誤契約，見 §8）。
- 工具簽名 `backtesting_list_strategies(strategy_name: str = "")`；`readOnlyHint` 不變。

### A4. `backtesting_generate_report`（backtest 域第 13 支工具）

- **新模組** `bawan/backtest/reporting.py`：移植 rtk `report.py`（199 行）—
  `METRICS` 8 項、`drawdown_series`、`monthly_returns`、三個 plotly figure 函式、`render_report_html`（jinja2
  `FileSystemLoader`＋`autoescape=True`）、`generate_report`、`_check_label`（禁空/路徑分隔字元/".."）。
- **適配層**（rtk structural result → bawan `BacktestResult`）：
  - stats 8 項對映：`total_return`、`annual_return→annualized_return`、`sharpe_ratio→sharpe`、`sortino_ratio→sortino`、
    `max_drawdown`、`win_rate`、`profit_factor`（None→NaN 語義對齊 rtk `_PCT_METRICS` 格式化）、`total_trades→num_trades`；
  - `equity_curve: dict[str,float]` → `pd.Series`（index=date）；`drawdown_series: dict[str,float]` → `pd.Series`。
- **模板**：`bawan/backtest/templates/report.html.j2`（移植 rtk `src/parallel_rtk/templates/report.html.j2`）。
- **狀態性調整**：rtk 的 `ref` 機制丟棄（bawan 工具無狀態、無結果 store）→ 工具簽名
  `backtesting_generate_report(symbol, strategy="sma_cross", start_date=None, end_date=None, <既有引數>, out_dir="reports")`；
  工具內部 `service.run_backtest(...)` → `reporting.generate_report(...)` → 回傳
  `{path, strategy, symbol, timestamp, stats(8項)}`。
- **依賴與契約**：jinja2 加入 `[backtesting]` extra（plotly 已在）；`tools.py` 頂層永不 import reporting
  （函式本體 lazy import，沿 service 契約——base install 下 tools.py 仍可 collect）；
  `register()` 沿 `_backtesting_extra_available()` gate。
- **import-linter**：`reporting` 加入 "Bawan backtest layers are forward-only" 第三層
  （`engine | optimization | analysis | strategies | reporting`）；"service and tools never import other domains"
  契約的 source_modules 加 `bawan.backtest.reporting`（reporting 不 import 其他域）。
- **輸出目錄**：`out_dir` 預設 `"reports"`（CWD 相對；`_check_label` 防穿越）。CWD 絕對化策略見 §8。

### A5. 檔案與 skills

- `README.md`：工具數 254→256；依賴表加 jinja2（`[backtesting]` extra）。
- `skills/bawan-mcp.md`：新增兩支工具條目（`### tool_name` 格式）＋「工具分類索引」計數更新
  （market_data 個股行情節＋1、backtesting 節＋1）。
- `FEATURE-MAP.md`：工具清單如有計數/清單段落則同步（實作者確認該檔結構，見 §8）。

---

## 3. Scope B — RD-Agent 研究迴圈（提案，待本設計審定）

### B1. Ledger（新網域 `bawan/research_loop/`）

- **表**（`portfolio/journal.py` 模式：SQLAlchemy Core `Table`＋`MetaData`、python-side `_now` default/onupdate、JSON 欄位）：
  - `research_experiments`：id、`signature`(String, unique index — dedup)、hypothesis(Text)、strategy(String)、
    symbol(String, index)、start_date/start_date(String)、parameters(JSON)、status(String: proposed|running|completed|abandoned)、
    notes(Text nullable)、created_at/updated_at。
  - `research_findings`：id、experiment_id(Integer, index)、kind(String: hypothesis_test|metric_observation|factor_evaluation|other)、
    content(Text)、metrics(JSON nullable)、created_at。
- **服務**：`service.py` `LedgerService` — create/list/update/record_finding/get_summary；
  dedup：`signature = sha256(hypothesis|strategy|symbol|start|end|sorted(params))` → create 時撞 signature
  回傳 `{duplicate: true, existing_id: ...}`（不新建）。
- **建表**：沿 `platform/db.py` 的 memoized `create_all`＋column-add 路徑（journal 先例）——`METADATA` 掛同一 helper。
- **工具 4 支**（`research_loop_*`；**非 read-only**——會持久化，annotations 沿 portfolio tools_journal 寫入類先例）：
  - `research_loop_create_experiment(hypothesis, strategy, symbol, start_date="", end_date="", parameters=None)`
  - `research_loop_list_experiments(status="", symbol="", limit=20)`
  - `research_loop_update_experiment(experiment_id, status, notes="")`
  - `research_loop_record_finding(experiment_id, kind, content, metrics=None)`
- **註冊**：`__init__.py` `register_tools(registrar, client)` lazy wiring（函式本體 import platform.config/db）；
  `discover_tool_modules()` 自動發現（`bawan/research_loop/` 有 `__init__.py` 即入列，非 `_INFRASTRUCTURE_PACKAGES`）。
- **SOURCE_TAGS**：`"bawan.research_loop": frozenset()` — 只讀寫本地 bawan.db、不讀任何外部資料源
  （scheduler 先例 `registry.py:72-74`：空 tag 集合即為宣告，無 tag 工具不受 source visibility 過濾）。
- **import-linter**：加兩條約（layers forward-only；core never imports other domains —
  forbidden 對齊 portfolio 先例：market_data/technical/backtest/chips/derivatives）。
- **可用性**：工具always註冊（無 extra gate——純 SQLAlchemy＋stdlib）；prompt 則 gated（B3）。

### B2. Signal→Factor 橋（backtest 域第 14 支工具）

- `backtesting_export_signals(symbol, strategy, start_date="", end_date="", <既有引數>)`：
  `service._fetch_frame(symbol, start, end)` ＋ `signal_dispatch.generate_signals(frame, strategy, params)` →
  records `[{"ticker": symbol, "date": "YYYY-MM-DD", "value": 1.0|0.0}]`（1=long、0=flat；warmup NaN→0）。
- **無狀態**：dedup 責任在迴圈側（ledger signature）；工具本身不寫任何東西 → `readOnlyHint=True`。
- **消費端**：`factor_ic(records, horizon)`／`factor_quantile_returns(records, horizon, n_quantiles)`／
  `factor_turnover(records, periods)` — records 格式完全對齊（factor/tools.py:46-82）。
- `[backtesting]` gated（沿 tools.py register gate）。

### B3. Prompt `run_research_loop`（`platform/prompts.py`）

- `async def run_research_loop(ticker: str, hypothesis: str) -> str`；
  `register(mcp)` 加 `_backtesting_extra_available()` gate（prompt 數 3→4，沿 `run_backtest_workflow` 先例 prompts.py:92-99）。
- 本體＝研究迴圈指令碼（f-string，沿 `run_backtest_workflow` 風格＋anti-hallucination 護欄＋教育性免責宣告）：
  1. `research_loop_create_experiment(...)` 登記假設（撞 signature 則沿用 existing_id）；
  2. `backtesting_list_strategies()`／`backtesting_parse_strategy(...)` 選策略；
  3. `backtesting_run_backtest(...)` 基線；`backtesting_optimize_strategy(...)` 尋優；
  4. `backtesting_export_signals(...)` → `factor_ic`/`factor_quantile_returns`/`factor_turnover` 評估訊號品質；
  5. `backtesting_generate_report(...)` 產 HTML 報告；
  6. `research_loop_record_finding(...)` 記錄發現（只引用工具輸出數字）；`research_loop_update_experiment(...)` 推進狀態；
  7. 停止條件：假設被驗證／被拒絕／迴圈預算耗盡；每輪結論寫回 ledger。

### B4. Playbook `skills/bawan-research-loop.md`

- 格式沿 `skills/bawan-stock-analysis.md`；內容：迴圈 walkthrough、factor 橋配方（signal records → factor 工具引數）、
  dedup 規則（signature 語義）、停止條件、易混淆對照（`export_signals` vs `run_backtest`：訊號序列 vs 績效指標）。

---

## 4. Scope C — qlib 處置（提案：**本輪不整合**，待使用者核准）

理由：(a) 依賴重量——qlib 自帶資料 stack／模型依賴，與 bawan 精簡依賴政策衝突；
(b) Python 版本風險——qlib 官方支援矩陣 vs bawan `requires-python>=3.12`（venv 3.13 未驗證）；
(c) 功能重疊——factor/backtest/technical 域已覆蓋 qlib alpha 研究主場景，rtk 整合後 qlib 無獨特工具價值；
(d) 資料 schema 衝突——qlib 需自家 bin 格式 data dump，與 bawan md_* schema 雙軌維護成本高。
若將來需要：獨立 `[qlib]` extra＋薄 wrapper 網域（如 `bawan/qlib_bridge/`），不影響本設計其他部分。

---

## 5. 依賴與順序

A1–A5 互相獨立；B2 依賴 A2（新策略模板讓訊號匯出.coverage 完整，但只用既有 signals 亦可先行）；
B3 prompt 引用 A4 報告工具 → B3 排 A4 之後。建議批次（每批 TDD red-green＋獨立 commit，bawan 慣例 direct commit master）：

| 批次 | 內容 | 驗收 |
|------|------|------|
| B1 | A1 symbols 工具 | 真 DB schema fixture 測試＋error 契約 |
| B2 | A2 ＋2 模板 ＋ A3 filter | 訊號語義測試（port rtk）＋向後相容測試 |
| B3 | A4 report 工具 | structural 適配測試＋HTML 含 equity/drawdown/heatmap/stats |
| B4 | B1 ledger 網域 | CRUD＋dedup＋discover/SOURCE_TAGS 測試＋contracts green |
| B5 | B2 export_signals ＋ B3 prompt | records 格式測試＋prompt 註冊測試（4 prompts） |
| B6 | B4 playbook ＋ A5 檔案 | 檔案計數與實際一致（254→256→261 工具、3→4 prompts） |

工具數軌跡：254 →（A1＋A4）256 →（B1×4＋B2×1）261；prompts 3→4（B3）。

---

## 6. 非目標 / anti-goals

- 不搬 rtk `engine.py`／`data.py` 直接讀取層／`sweep.py`／`server.py`（判定表放棄項）。
- 不改 bawan 既有工具簽名（唯一例外：`list_strategies` 加可選引數，向後相容）。
- 不引入 qlib（§4 提案，待核準）。
- 不做研究迴圈的 UI／前端（prompt＋playbook 即interface）。
- 不移動 parallel-rtk repo 本身（archive 保留，路徑參照）。
- 不動 rtk 的 wagui spec store（`stock/.wagui/stores/` 現狀保留；本整合如需 spec nodes 另行掛 `bawan` store）。

---

## 7. 驗收標準（green-or-blocked）

- **A**：四項行為各有測試；全量 pytest green；import-linter green；README/skills 計數一致；
  base install（無 `[backtesting]`）下 tools.py 可 collect、register 零工具＋warning（既有契約不破壞）。
- **B**：ledger CRUD＋dedup 測試；`export_signals` records 與 factor 工具消費格式等價；
  `discover_tool_modules()` 含 `bawan.research_loop` 且 `source_tags()` 不 raise；contracts green。
- **檔案**：設計／plan／ledger 落 `stock/bawan/`；程式碼／測試／skills 落 `stock/bawan-mcp/`。

## 8. 留給實作者決定的事

1. `reporting.py` 在 layer contract 的精確位置（本設計提議第三層；若 reporting 需要 service 型別則改掛 service 層）。
2. parser 是否加 stochastic/bbands 關鍵字分支（若 `validate_strategy` 以 templates 為準則可最小化）。
3. `list_strategies(strategy_name=...)` 找不到時的錯誤形態（空 dict vs error dict——對齊現有契約）。
4. ledger findings 對 experiments 用 DB 級 FK 還是應用層關聯（對齊 journal 先例）。
5. `reports/` 預設目錄的 CWD 絕對化策略（相對 CWD vs platform settings 新節——傾向相對 CWD，零 settings 改動）。
6. `FEATURE-MAP.md` 是否含工具計數段落需要同步。