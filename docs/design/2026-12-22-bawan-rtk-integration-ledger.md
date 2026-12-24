# rtk-integration ledger — parallel-rtk → bawan 整合（A1–A5＋B1–B4）

Design/plan（權威）：../../../docs/design/2026-12-22-bawan-rtk-integration-design.md ＋ 同日期 plan.md。
User authorization：m00427（草案過關：Q-A 增加常用策略、Q-B 成交時機選 2、Q-C sweep 排序鍵→Sharpe、Q-D reports/ 檔名 timestamp+策略+symbol）＋「A+B 照設計做」＋「Native」（執行模式＝本 session 直接執行，non-subagent）。
Baseline：master 1e9a8db、254 tools、12 prompt 範本（run_backtest_workflow 選裝，未安裝時 11）。
Source repo：/mnt/md0/raid0_home/sensei/works/temp/vectorbt/parallel-rtk（rdk 上游移植來源）；RD-Agent 語彙僅作 B1–B3 設計參照。
慣例：direct commit master（沿用本 repo 既有裁示）；每 task TDD（red→green→gates→commit）。

## 工具數軌跡

254 →(T1 A1)→ 255 →(T3 A4)→ 256 →(T4 B1×4)→ 260 →(T5 B2×1)→ **261**。
Prompts：12 →(T5 B3)→ **13**（9 工具使用＋4 工作流程；run_backtest_workflow 與 run_research_loop 均選裝，未安裝時 11）。

## Task 1 — A1 market_data_list_symbols（commit e9e565e）

`feat(market_data): add market_data_list_symbols tool (rtk A1 port)`（5 files、+232/−4；+5 test defs）。

- `bawan/market_data/history/symbols.py`：SQL 自 rtk data.py **verbatim**；`history/__init__.py` Phase 1b lazy 接線模式（package 層零 DB import，register_tools 內才 resolve）。
- 測試 `tests/market_data/test_symbols_tools.py`。

## Task 2 — A2+A3 策略移植 bbands_breakout／stochastic_cross（commit 2cb90d3）

`feat(backtest): port bbands_breakout + stochastic_cross strategies from parallel-rtk (rtk Task 2)`（10 files、+464/−20；+13 test defs）。

- `bawan/backtest/templates/`：14 型（＋bbands_breakout、＋stochastic_cross）；`signals.py` helpers `_hold_state/_crossed_above/_crossed_below/_state_transitions`（rtk verbatim 語義）；parser 分支（bbands 插在 "band" 前）；`service.list_strategies(strategy_name=None)` 過濾；tools.py passthrough。
- **成交時機＝使用者裁示 Q-B 選 2**：次日開盤成交（刻意偏離 vectorbt 同日收盤語義；equivalence/parity 比對僅適用指標報酬語義）。
- 測試 `tests/backtest/test_rtk_strategies.py`（14 parity）。GOLDEN_RUNS 新策略 pinned（實際跑 generate_signals＋run_backtest 計算，不可推導）：bbands_breakout (5,5,−0.1117662059368029,5)、stochastic_cross (1,0,−0.02640636026402135,1)。
- 驗證：backtest+contract 1281 passed；全套件 **3363 passed 0 failed**。
- 【偏離】工具引數預設 `None` 非計劃的 `""`；錯誤訊息 `"Unknown strategy: {name}"` 非計劃的 `"Strategy '<name>' not found"`。

## Task 3 — A4 backtesting_generate_report（commit 9580e82）

`feat(backtest): add backtesting_generate_report tool (rtk A4 port)`（8 files、+657/−15；+16 test defs）。

- `bawan/backtest/reporting.py`＋Jinja2 模板：plotly equity/drawdown/交易標記、自包含 HTML；圖表資料不離開模組（回傳僅 path＋stats）；bawan 型 BacktestResult→rtk stats 鍵對映（annual_return→annualized_return、sharpe_ratio→sharpe、sortino_ratio→…）；plotly/jinja2 lazy import（模組 import graph 維持 vectorbt-free，gate 內才 resolve）。
- pyproject `[backtesting]` extra ＋ `jinja2>=3.1`；uv.lock relock（plotly 7.2.0、jinja2 3.1.6 已在 venv）。
- 測試 `tests/backtest/test_reporting.py`；全套件綠（macro 計數 254→256 同步）。
- 【偏離】`_drawdown_figure` 改收 drawdown Series（rtk 收 equity 內部計算；設計要求 drawdown dict→Series Conversion 要有用途）；工具簽名複製 run_backtest 全簽名＋`out_dir="reports"`（CWD 相對 Path）；報告檔名＝timestamp＋策略＋symbol（Q-D 裁示）。

## Task 4 — B1 research_loop ledger（commit a0738fe）

`feat(research_loop): add experiment ledger domain (RD-Agent B1)`（11 files、+772/−2；+19 test defs）。

- 新網域 `bawan/research_loop/`（types/service/tools/db）：experiment ledger＝signature dedup＋狀態生命週期 proposed|running|completed|abandoned。dedup 簽名＝`sha256(hypothesis|strategy|symbol|start|end|sorted params JSON)`；撞簽名回 `{"duplicate": true, "existing_id"}` 不插入。
- 4 支工具 `research_loop_{create_experiment,list_experiments,update_experiment,record_finding}`：**always registered**（registry SOURCE_TAGS 空 frozenset＝不讀外部資料源，scheduler 先例）；write annotations（portfolio `_ADD_ANNOTATIONS` 先例）、寫入本地 SQLite bawan.db（runtime 產物、untracked）。
- `bawan/platform/registry.py`：新增 `"bawan.research_loop": frozenset()`；import-linter 契約 +2（共 13 kept, 0 broken）。
- 測試 `tests/research_loop/`：85 passed；全量 suite 3399 passed＋5 failed＝**純 PATH 環境問題**（lint-imports 契約測試用 shutil.which——`cd bawan-mcp && PATH="$PWD/.venv/bin:$PATH" .venv/bin/python -m pytest tests/ -q` 即 5 passed），實際 3404 passed 0 failed。
- 【lesson】red 期抓到 double-wrap bug：`session.execute(insert_…())` 把已 execute 的 int 再傳進 session.execute（sqlalchemy ArgumentError "Executable SQL or text() construct expected, got 1"）→ 改直接呼叫＋`session.commit()`。

## Task 5 — B2 export_signals＋B3 run_research_loop prompt（commit d2fd654）

`feat: add backtesting_export_signals tool + run_research_loop prompt (RD-Agent B2/B3)`（9 files、+335/−14；+11 test defs）。

- `service.export_signals`：每 bar 一筆 `{"ticker","date":"YYYY-MM-DD","value":1.0|0.0}`（warmup 窗內 0.0 **float 非 NaN**）；不執行回測、不寫入；回傳 `{"status","records","record_count"}`——橋接 factor 域 `factor_ic/factor_quantile_returns/factor_turnover`。
- `bawan/platform/prompts.py`：`run_research_loop(ticker, hypothesis="")` 第 4 支工作流程 prompt（[backtesting] gate 內註冊、docstring "4 total"）。
- 測試 `tests/backtest/test_export_signals.py`＋`tests/unit/test_research_loop_prompt.py`；全套件 **3413 passed**。
- 【偏離】start/end 預設 `None` 非 `""`；hypothesis 預設 `""`；回傳鍵對齊 plan 用 `record_count`。

## Task 6 — 檔案同步＋playbook（commit 0ef58f4）

`docs: sync tool counts and add research-loop playbook (rtk integration, 261 tools)`（3 files、+138/−11）。

- 新檔 `skills/bawan-research-loop.md`：五步研究迴圈（hypothesis→登記→回測/匯出→factor 橋→finding）、factor 橋配方（export_signals records 格式→factor_* 工具）、dedup 規則、停止條件、export_signals vs run_backtest 對比表。
- `README.md`（6 處）＋`skills/bawan-mcp.md`（8 處）：計數 254→261／12→13 prompts；市場資料 145→146（＋list_symbols）、回測 12→14（＋generate_report、＋export_signals）、新列「研究迴圈 research_loop 4」；新 §17 研究迴圈工具條目＋backtest 兩新條目。
- 【更正】探查期發現摘要宣稱「ledger/playbook 已寫」不實——兩檔實際皆不存在，已於本 task 補寫（git log 為證：Task 1–5 commits 全在）。
- Gates（Step 4，全綠證據）：全套件 **3413 passed, 221 deselected, 1 xfailed**（212.73s）；lint-imports **13 contracts kept, 0 broken**。

## 最終狀態

master 0ef58f4；261 tools／13 prompts；suite 3413 passed/1 xfailed/221 deselected；contracts 13 kept。
設計檔狀態行已改「已核准（design gate passed）→已執行」；plan Task 1–6 checkbox 全勾。