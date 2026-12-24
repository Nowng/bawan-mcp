# bawan ← parallel-rtk 整合實施計劃 — 工具整合＋RD-Agent 研究迴圈

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 parallel-rtk 的 7 工具判定表落地進 bawan（A1 symbols 工具、+2 策略模板、list_strategies 過濾、generate_report），並建 RD-Agent 研究迴圈（ledger 網域 4 工具、export_signals、run_research_loop prompt、playbook）；工具數 254→261、prompts 3→4，全綠。

**Architecture:** rtk 的 server.py／engine.py／data.py 直接讀取層／sweep.py 零搬移；工具全數以 bawan 命名慣例（ToolRegistrar＋discover_tool_modules）重新落地。新頂層網域 `bawan/research_loop/`（ledger 持久化＋簽名 dedup）＋ backtest 域 `reporting` 層（plotly HTML）。prompt＋playbook 即研究迴圈介面。移植源一律指 parallel-rtk archive repo（唯讀參照）。

**Tech Stack:** Python ≥3.12（venv 3.13）、fastmcp 4.1.3＋ToolRegistrar、SQLAlchemy Core（sync engine）、pandas/numpy、vectorbt＋plotly＋jinja2（新依賴，`[backtesting]` extra）、pytest、import-linter。

**Spec:** `/home/sensei/works/stock/../../../docs/design/2026-12-22-bawan-rtk-integration-design.md`（已核准：判定表 m01403＋「A+B 照設計做」m01530）

## Global Constraints

- repo／工作目錄：`/home/sensei/works/stock/bawan-mcp`（git，direct commit master，conventional commit 如 `feat(market_data): …`）；`/home/sensei/works/stock/bawan/` 為檔案目錄（非 git），設計／plan／ledger 只落這裡。
- rtk 參照庫（唯讀，不搬移不修改）：`/mnt/md0/raid0_home/sensei/works/temp/vectorbt/parallel-rtk/` — 移植源：`src/parallel_rtk/report.py`（199 行）、`strategies.py:133-200`（S3/S7 訊號語義）、`indicators.py:225`（M4-031 %K）、`data.py`（list_symbols SQL）、`templates/report.html.j2`。
- 測試指令：`cd /home/sensei/works/stock/bawan-mcp && uv run python -m pytest <path> -q`；全量 `uv run python -m pytest -q`。Lint：`uv run lint-imports`。
- 依賴：jinja2 加入 pyproject.toml `[backtesting]` extra，然後 `uv sync --extra backtesting`。
- 錯誤契約（所有工具）：`try/except` → `{"status": "error", "error": str(exc)}  # noqa: BLE001`。
- Lazy import：package 級零 DB／網路／extra 依賴接觸（history/__init__.py Phase 1b pattern）；`backtest/tools.py` 頂層永不 import reporting。
- 註冊：新網域必須 `__init__.py` 暴露 `register_tools(registrar, client)`（discover_tool_modules 自動發現）；SOURCE_TAGS 加 `"bawan.research_loop": frozenset()`（platform/registry.py scheduler 先例 :72-74）。
- 標註：新工具一律 `readOnlyHint=True`；例外＝research_loop 4 支寫入類工具（註冊風格沿 `bawan/portfolio/tools_journal.py` 先例——實作前先讀該檔）。
- 不改既有工具簽名（唯一例外：`backtesting_list_strategies` 加可選引數 `strategy_name: str = ""`，向後相容）。
- 不引入 qlib（設計 §4）；不移動 parallel-rtk repo（§6）；不動 `stock/.wagui/stores/`。
- 測試先行：每 task 先寫失敗測試（red）→ 實作（green）→ commit；每批次獨立 commit。
- prompts：`run_research_loop` 以 `_backtesting_extra_available()` gate（platform/prompts.py，沿 run_backtest_workflow 先例）。
- 設計 §8 六件實作者裁決**已定案**（內嵌於任務步驟）：①reporting 掛 backtest 第三層（engine｜optimization｜analysis｜strategies｜reporting）；②parser 新分支插在 bollinger／"band" 分支**之前**；③strategy_name 找不到 → error dict；④findings 應用層關聯（Integer＋index，無 FK）；⑤reports/ 預設目錄 CWD 相對；⑥FEATURE-MAP.md 條件式同步（有工具計數／清單段落才改）。

## Review Focus

1. **parser "bbands" 子字串捕獲**：parser.py:68 `elif "bollinger" or "band"` 在前——"bbands breakout" 含 "band" 會被誤捕成 bollinger。新分支必須插在其**之前**；測試同時涵蓋 "bbands breakout"→bbands_breakout 與 "bollinger band"→bollinger（回歸）。
2. **計數斷言 12→14／254→261／prompts 3→4**：test_templates、test_tools_availability、tests/unit/test_platform_prompts.py（:23 names set 斷言）、README、skills/bawan-mcp.md 索引——凡斷言計數處皆會因新增而爆；每 task 同步更新自己域的計數。
3. **reporting stats 鍵適配**：rtk stats 鍵（annual_return／sharpe_ratio／total_trades…）≠ bawan 欄位名（annualized_return／sharpe／num_trades…）；profit_factor None→NaN；equity_curve／drawdown_series dict[str,float]→pd.Series；以兩種 shape 的 structural stub 測試。
4. **ledger dedup 簽名確定性**：`sha256("hypothesis|strategy|symbol|start|end|sorted(params JSON)")`——params dict 順序必須 sorted 序列化；重複 create 回 `{"duplicate": true, "existing_id": ...}` 且**不插入新列**；測試以相同 params create 兩次。
5. **export_signals warmup NaN→0.0**：factor 工具消費 `{"ticker", "date": "YYYY-MM-DD", "value": float}`——NaN 滲進 records 會破壞 IC 計算；warmup 列必須是 0.0 float；測試涵蓋 warmup 窗。

---

### Task 1 — A1：market_data_list_symbols（history 組＋1 工具）

**Files:**
- Create: `bawan/market_data/history/symbols.py`
- Modify: `bawan/market_data/history/__init__.py`（register_tools Phase 1b lazy 區塊接線 symbols）
- Test: `tests/market_data/test_symbols_tools.py`（新增）

**Interfaces:**
- Consumes: `platform.db.read_only_session_scope`／`create_engine_from_settings`（函式本體 lazy import）；schema `md_stocks`／`md_price_bars`（與 rtk SQL 同構；MD_STOCKS/MD_PRICE_BARS 定義於 `bawan/market_data/price_history_store.py:53` 附近）。
- Produces: `symbols.configure(engine)`；`symbols.register_tools(registrar)`；MCP 工具 `market_data_list_symbols()` → `{"symbols": [{"symbol","company_name","first_date","last_date","bar_count"}], "record_count": N}`（async；readOnlyHint=True；error dict 契約）。

- [x] **Step 1: 寫失敗測試** `tests/market_data/test_symbols_tools.py`：以 tmp SQLite＋`MetaData()` create_all 建 md_stocks／md_price_bars（import 自 price_history_store），插入 3 檔（如 2330/2317/2454）各數根 bars；呼叫工具函式（注入 engine）斷言：①依 symbol 排序 ②bar_count 正確 ③first_date／last_date 為 "YYYY-MM-DD" 字串 ④record_count==3；⑤壞 engine → `{"status": "error", "error": ...}`；⑥空表 → symbols=[] record_count=0。
- [x] **Step 2:** `uv run python -m pytest tests/market_data/test_symbols_tools.py -q` → 預期 FAIL（symbols 模組未建）。
- [x] **Step 3: 實作** `bawan/market_data/history/symbols.py` — SQL 自 rtk `data.py` list_symbols verbatim 移植：
  ```sql
  SELECT s.symbol, s.company_name, MIN(b.date) AS first_date,
         MAX(b.date) AS last_date, COUNT(b.id) AS bar_count
  FROM md_stocks s JOIN md_price_bars b ON b.stock_id = s.id
  GROUP BY s.id, s.symbol, s.company_name ORDER BY s.symbol
  ```
  `configure(engine)` 存 engine；工具函式本體 lazy import session helper；date 序列化 "YYYY-MM-DD"。
- [x] **Step 4: 接線** `bawan/market_data/history/__init__.py` register_tools 的 Phase 1b lazy 區塊（price_history 接線後、同一 engine 變數）：`from . import symbols; symbols.configure(engine); symbols.register_tools(registrar)`。
- [x] **Step 5:** `uv run python -m pytest tests/market_data/ -q` → 預期全 PASS（新測試＋既有 history 測試回歸）。
- [x] **Step 6:** `git add bawan/market_data/history/symbols.py bawan/market_data/history/__init__.py tests/market_data/test_symbols_tools.py && git commit -m "feat(market_data): add market_data_list_symbols tool (rtk A1 port)"`

---

### Task 2 — A2＋A3：＋2 策略模板＋list_strategies 過濾

**Files:**
- Modify: `bawan/backtest/templates.py`（STRATEGY_TEMPLATES 12→14 鍵）、`bawan/backtest/signals.py`（dispatch＋2 分支）、`bawan/backtest/parser.py`（關鍵字分支）、`bawan/backtest/service.py`（list_strategies 過濾＋categories 對映）、`bawan/backtest/tools.py`（list_strategies 簽名）
- Test: `tests/backtest/test_rtk_strategies.py`（新增）；Modify: `tests/backtest/test_templates.py`、`test_parser.py`、`test_service.py`、`test_tools.py` 內既有計數／分支斷言

**Interfaces:**
- Consumes: rtk `strategies.py:133-200`（S3 stochastic_cross／S7 bbands_breakout 訊號語義 verbatim）、rtk `indicators.py:225`（M4-031 %K 公式，min_periods=k_window）。
- Produces:
  - `STRATEGY_TEMPLATES["stochastic_cross"]`＝{"name","description","parameters":{"k_window":14,"d_window":3,"oversold":20.0,"overbought":80.0},"optimization_ranges":{"k_window":[10,14,20],"d_window":[3,5],"oversold":[15,20,25,30],"overbought":[70,75,80,85]},"code":vectorbt 註解字串}
  - `STRATEGY_TEMPLATES["bbands_breakout"]`＝parameters {"window":20,"alpha":2.0}、ranges {"window":[10,15,20,30],"alpha":[1.5,2.0,2.5]}
  - `generate_signals` 新分支（回同型 (entries, exits) Series）：`bbands_breakout`（close>upper→做多；close 回檔<middle→平倉，持倉狀態）；`stochastic_cross`（%K 上穿 %D 且 %K<oversold→做多；%K 下穿 %D 且 %K>overbought→平倉）
  - `parser.parse_simple`："bbands"/"stochastic" 分支，**插在 :68 bollinger/"band" 分支之前**
  - `service.list_strategies(strategy_name: str | None = None)`；categories 對映：stochastic_cross→mean_reversion、bbands_breakout→trend_following
  - 工具 `backtesting_list_strategies(strategy_name: str = "")`；找不到 → `{"status": "error", "error": "Strategy '<name>' not found"}`

- [x] **Step 1: 寫失敗測試** `tests/backtest/test_rtk_strategies.py`：①模板總數==14、兩新鍵存在且各有 optimization_ranges；②訊號語義（合成 close 序列：構造 bbands 突破會觸發的段→entries 含該點；構造 %K/%D 交叉段→entries/exits 對應；warmup 段為 False）；③parser："bbands breakout"→strategy_type=="bbands_breakout"、"stochastic cross"→"stochastic_cross"、"bollinger band"→"bollinger"（回歸）、"breakout channel"→"breakout"（回歸）；④`list_strategies()` 回 14 支、`list_strategies(strategy_name="sma_cross")` 只回 1 支且引數完整、`strategy_name="nonexistent"`→error dict；⑤categories 對映斷言。
- [x] **Step 2:** `uv run python -m pytest tests/backtest/test_rtk_strategies.py -q` → 預期 FAIL。
- [x] **Step 3: 實作** templates（自 rtk templates 對應項移植＋code 字串改寫為 vectorbt 格式）→ signals 兩分支（自 rtk strategies.py:133-200 verbatim 語義移植，走既有 indicators 模組：%K 用 rtk M4-031 公式 min_periods=k_window；bbands 用既有 Bollinger Bands 計算）→ parser 分支（注意 Step 1 測試③的四個回歸案例）→ service 過濾＋categories → tools 簽名加參（向後相容：不傳＝現行行為）。
- [x] **Step 4: 更新既有計數斷言**（test_templates 12→14、test_parser/test_service/test_tools 涉新分支處）；`uv run python -m pytest tests/backtest/ -q` → 預期全 PASS。
- [x] **Step 5:** `git add -A bawan/backtest tests/backtest && git commit -m "feat(backtest): add stochastic_cross/bbands_breakout templates + strategy_name filter (rtk A2/A3)"`
---

### Task 3 — A4：backtesting_generate_report（backtest 域第 13 支工具）

**Files:**
- Create: `bawan/backtest/reporting.py`、`bawan/backtest/templates/report.html.j2`
- Modify: `bawan/backtest/tools.py`（＋第 13 支工具）、`pyproject.toml`（`[backtesting]` ＋jinja2）、import-linter 契約檔（第三層 `bawan.backtest.reporting`；service／tools 契約 source_modules 加入 reporting——契約檔路徑以 `grep -rn importlinter pyproject.toml setup.cfg .importlinter 2>/dev/null` 為準）
- Test: `tests/backtest/test_reporting.py`（新增）

**Interfaces:**
- Consumes: rtk `report.py` 199 行（METRICS 8 項、drawdown_series、monthly_returns、三個 plotly figure 函式、render_report_html（jinja2 FileSystemLoader＋autoescape=True）、generate_report、_check_label）＋rtk `templates/report.html.j2`；bawan `BacktestResult`（stats 8 鍵：total_return、annualized_return、sharpe、sortino、max_drawdown、win_rate、profit_factor、num_trades；equity_curve／drawdown_series 為 dict[str,float]）。
- Produces: `reporting.generate_report(result, symbol, strategy, out_dir) -> str`（輸出路徑）；工具 `backtesting_generate_report(symbol, strategy="sma_cross", start_date=None, end_date=None, out_dir="reports", <既有 run_backtest 引數照抄>)` → `{"path", "strategy", "symbol", "timestamp", "stats"(8 鍵)}`；工具內部＝service.run_backtest → reporting.generate_report。stats 鍵適配＝rtk 鍵名→bawan 欄位名對映表（annual_return→annualized_return、sharpe_ratio→sharpe、total_trades→num_trades 等，8 鍵全對映；profit_factor None→NaN）。

- [x] **Step 1: 寫失敗測試** `tests/backtest/test_reporting.py`：①structural stub result（rtk 型 stats 鍵＋dict 曲線）→ generate_report 產出 HTML 檔、回傳 stats 8 鍵正確對映（含 profit_factor None→NaN）；②HTML 含 equity／drawdown／heatmap／monthly／stats 五區塊（以 section id／標題字串斷言）；③_check_label 拒 ""／".."/"/"／"a/b"；④out_dir 預設 "reports"（CWD 相對）；⑤`backtest/tools.py` 頂層不 import reporting（讀原始碼斷言頂層 import 無 reporting——lazy import 契約）；⑥bawan 型 result（既有欄位名）同樣可 render（兩種 shape）。
- [x] **Step 2:** `uv run python -m pytest tests/backtest/test_reporting.py -q` → 預期 FAIL。
- [x] **Step 3:** pyproject `[backtesting]` ＋jinja2 → `uv sync --extra backtesting`。
- [x] **Step 4: 實作** reporting.py（自 rtk report.py verbatim 移植＋stats 適配層；plotly 三函式照搬）＋templates/report.html.j2（自 rtk 模板移植）＋tools.py 新工具（`_backtesting_extra_available()` gate 內、readOnlyHint=True、error dict 契約、out_dir pathlib 處理）。
- [x] **Step 5: import-linter 契約更新**（reporting 第三層；source_modules ＋reporting）→ `uv run lint-imports` → 預期 green。
- [x] **Step 6:** `uv run python -m pytest tests/backtest/ -q` → 預期全 PASS（含 test_tools_availability 既有 gate 契約不變）。
- [x] **Step 7:** `git add bawan/backtest tests/backtest pyproject.toml uv.lock <契約檔> && git commit -m "feat(backtest): add backtesting_generate_report tool (rtk A4 port)"`

---

### Task 4 — B1：research_loop ledger 網域（新網域 4 工具）

**Files:**
- Create: `bawan/research_loop/__init__.py`、`bawan/research_loop/db.py`、`bawan/research_loop/service.py`、`bawan/research_loop/tools.py`
- Modify: `bawan/platform/registry.py`（SOURCE_TAGS ＋ `"bawan.research_loop": frozenset()`，scheduler 先例 :72-74）、`bawan/platform/db.py`（新表 METADATA 納入 create_all 路徑——先讀 `bawan/portfolio/journal.py` 表註冊先例照做）、import-linter 契約（research_loop 層級 forward-only；core-never-imports-other-domains forbidden 對齊 portfolio 先例）
- Test: `tests/research_loop/__init__.py`、`tests/research_loop/test_service.py`、`tests/research_loop/test_tools.py`、`tests/research_loop/test_registry.py`

**Interfaces:**
- Consumes: `bawan/portfolio/journal.py` 模式（Core Table＋MetaData、python-side `_now` default/onupdate、JSON 欄位）；platform/db.py ensure_schema memoized 路徑。
- Produces:
  - `research_experiments`：id、signature（String unique index）、hypothesis（Text）、strategy（String）、symbol（String index）、start_date（String）、end_date（String）、parameters（JSON）、status（String：proposed｜running｜completed｜abandoned）、notes（Text nullable）、created_at／updated_at
  - `research_findings`：id、experiment_id（Integer＋index，**應用層關聯、無 FK**——設計 §8④定案）、kind（String：hypothesis_test｜metric_observation｜factor_evaluation｜other）、content（Text）、metrics（JSON nullable）、created_at
  - `LedgerService`：create／list／update／record_finding／get_summary；簽名＝`sha256("hypothesis|strategy|symbol|start|end|sorted(params JSON)")`，碰撞回 `{"duplicate": true, "existing_id": ...}` 且不插入
  - 4 支工具（**非 read-only**、註冊風格沿 tools_journal 先例、無 extra gate＝永遠註冊）：`research_loop_create_experiment(hypothesis, strategy, symbol, start_date="", end_date="", parameters=None)`；`research_loop_list_experiments(status="", symbol="", limit=20)`；`research_loop_update_experiment(experiment_id, status, notes="")`；`research_loop_record_finding(experiment_id, kind, content, metrics=None)`

- [x] **Step 1: 寫失敗測試**：`test_service.py`——CRUD 全流程；相同 params create 兩次→第二次 duplicate＋existing_id＋表內仍 1 列；不同 params→2 列；list 過濾 status／symbol＋limit；update 改 status＋notes；record_finding 掛 experiment。`test_registry.py`——discover_tool_modules() 含 "bawan.research_loop"；source_tags() 對新網域不 raise；無 `[backtesting]` 時 4 支仍註冊。`test_tools.py`——4 支工具呼叫路徑＋error dict 契約＋寫入類標註。
- [x] **Step 2:** `uv run python -m pytest tests/research_loop/ -q` → 預期 FAIL。
- [x] **Step 3: 實作** db.py（表定義＋METADATA）→ service.py（LedgerService；dedup 簽名以 `json.dumps(params, sort_keys=True)` 確保確定性）→ tools.py（4 支；先讀 `bawan/portfolio/tools_journal.py` 照其註冊／標註風格）→ __init__.py（register_tools 入口）→ registry.py SOURCE_TAGS → db.py create_all 接線 → import-linter 契約。
- [x] **Step 4:** `uv run python -m pytest tests/research_loop/ tests/platform/ -q` → 預期全 PASS；`uv run lint-imports` → green。
- [x] **Step 5:** `git add bawan/research_loop bawan/platform tests/research_loop <契約檔> && git commit -m "feat(research_loop): add experiment ledger domain (RD-Agent B1)"`

---

### Task 5 — B2＋B3：backtesting_export_signals＋run_research_loop prompt

**Files:**
- Modify: `bawan/backtest/tools.py`（＋第 14 支工具）、`bawan/backtest/service.py`（export _helper：_fetch_frame＋generate_signals → records）、`bawan/platform/prompts.py`（run_research_loop＋register gate）
- Test: `tests/backtest/test_export_signals.py`（新增）；Modify: `tests/unit/test_platform_prompts.py`（names set 3→4＋新 prompt 引用測試）

**Interfaces:**
- Consumes: Task 2 的 `generate_signals`（14 型）；`service._fetch_frame(symbol, start, end)`；factor 工具 records 契約（`bawan/factor/tools.py:46`：每筆 `{"ticker", "date": "YYYY-MM-DD", "value": float}`）。
- Produces:
  - 工具 `backtesting_export_signals(symbol, strategy, start_date="", end_date="", <既有 run_backtest 引數照抄>)` → `{"records": [{"ticker","date","value"}], "record_count": N}`；value：1.0＝long／0.0＝flat；**warmup NaN→0.0 float**；readOnlyHint=True；`[backtesting]` gated
  - `prompts.run_research_loop(ticker: str, hypothesis: str) -> str`；register 以 `_backtesting_extra_available()` gate（3→4 prompts）；內文＝7 步研究迴圈指令碼（設計 §B3 steps 1-7：假說→ledger 登記→export_signals→factor 三工具評估→解讀→finding 記錄→結論；反幻覺 guardrails＋教育性免責——沿 run_backtest_workflow 風格）

- [x] **Step 1: 寫失敗測試**：`test_export_signals.py`——合成 frame（含 warmup 窗）→records 鍵恰為 ticker／date／value；date 格式 "YYYY-MM-DD"；warmup 列 value==0.0（**float，非 NaN**——以 `not math.isnan(v)` 斷言）；strategy 不在 14 型→error dict；無 `[backtesting]` 時不註冊（沿 test_tools_availability 模式）。`test_platform_prompts.py` 更新——names set=={"analyze_stock","review_portfolio","run_backtest_workflow","run_research_loop"}（extras 可用時）；仿 :52 先例斷言 run_research_loop("tsla","...") 文字引用真實工具名（research_loop_create_experiment／backtesting_export_signals／factor_ic 等）。
- [x] **Step 2:** `uv run python -m pytest tests/backtest/test_export_signals.py tests/unit/test_platform_prompts.py -q` → 預期 FAIL。
- [x] **Step 3: 實作** service export helper（generate_signals 後 close.shift 對齊？——**不**：entries/exits 原樣轉 1.0/0.0，NaN（warmup）→0.0；date 以 frame index 格式化）→ tools.py 新工具（gate 內、readOnlyHint、error 契約）→ prompts.py run_research_loop（gate 註冊）。
- [x] **Step 4:** `uv run python -m pytest tests/backtest/ tests/unit/ -q` → 預期全 PASS。
- [x] **Step 5:** `git add bawan/backtest bawan/platform tests/backtest tests/unit && git commit -m "feat: add backtesting_export_signals tool + run_research_loop prompt (RD-Agent B2/B3)"`

---

### Task 6 — B4＋A5：playbook＋檔案＋收尾 gates

**Files:**
- Create: `skills/bawan-research-loop.md`（格式沿 `skills/bawan-stock-analysis.md`）、`/home/sensei/works/stock/../../../docs/design/2026-12-22-bawan-rtk-integration-ledger.md`（執行記錄）
- Modify: `README.md`（工具數 254→261、prompts 3→4、依賴表＋jinja2 [backtesting]）、`skills/bawan-mcp.md`（＋7 工具條目：market_data_list_symbols、backtesting_generate_report、backtesting_export_signals、research_loop×4；分類索引計數同步：market_data ＋1、backtesting ＋2、research_loop 新段 ＋4）、`FEATURE-MAP.md`（**條件式**：有工具計數／清單段落才同步——設計 §8⑥）
- Test: 計數一致性驗證（實際 count vs 檔案數字）

- [x] **Step 1: 計數核對**——以 registry 實際列舉全部註冊工具名並計數（`uv run python -c` 走 discover＋registrar；或既有 count 測試）→ 預期 **261**；prompts 計數 → 預期 **4**。若與檔案數字不符先修正檔案再續。
- [x] **Step 2: 寫 playbook** `skills/bawan-research-loop.md`——迴圈走法（ledger 登記→export→factor 評估→finding→結論）、factor 橋配方（records 格式）、dedup 規則（同引數不重複登記）、停止條件（假說證偽／連續 N 次 IC 不顯著／使用者中斷）、`backtesting_export_signals` vs `backtesting_run_backtest` 容易混淆對比表。
- [x] **Step 3: 更新 README／skills／FEATURE-MAP** 計數與條目（Step 1 核對透過後）。
- [x] **Step 4: 全量 gates**——`uv run python -m pytest -q` 全綠；`uv run lint-imports` green；base-install collectability（test_tools_availability 既有契約透過）。
- [x] **Step 5:** `git add skills README.md FEATURE-MAP.md 2>/dev/null; git add -A && git commit -m "docs: sync tool counts and add research-loop playbook (rtk integration, 261 tools)"`
- [x] **Step 6: ledger 落檔**——`/home/sensei/works/stock/../../../docs/design/2026-12-22-bawan-rtk-integration-ledger.md`：逐 task commit hash、測試數變化（每批 green 證據）、偏離設計之處（如有）記錄；設計檔案狀態行更新為「已執行」。

---

## 驗收（設計 §7，green-or-blocked）

- **A**：四項行為各有測試；全量 pytest green；import-linter green；README／skills 計數一致；base install 下 tools.py 可 collect、register 零工具＋warning（既有契約不破壞）。
- **B**：ledger CRUD＋dedup 測試；export_signals records 與 factor 工具消費格式等價；discover_tool_modules() 含 bawan.research_loop 且 source_tags() 不 raise；contracts green。
- **檔案**：設計／plan／ledger 落 `stock/bawan/`；程式碼／測試／skills 落 `stock/bawan-mcp/`。
