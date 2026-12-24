# Phase 2 ledger — §2A 聯合組合回測 ＋ §2B 組合最佳化 ＋ §2C OHLCV 重取樣

Plan: ../../../docs/design/2026-12-18-bawan-phase2-plan.md（§2A/§2B/§2C，權威）。
Roadmap: ../../../docs/design/2026-12-18-bawan-ta-algo-roadmap-plan.md §4 Phase 2。
Spec nodes（store root=stock/.wagui/stores/bawan，均 confirmed）：
`bawan.taalgo.combined-portfolio-backtest`、`bawan.taalgo.portfolio-optimizer-reverse`、`bawan.taalgo.resample`。
User authorization: Phase 2 開工裁示（inline 執行、先 §2A）＋§2B spec confirm gate 多次重送確認。
Baseline: master 512d5e5（Phase 1 收尾後）、241 tools、suite 3159 passed/221 deselected/1 xfailed。

## §2A — 聯合組合回測（vectorbt cash_sharing）

**Commit: b63a49a** `feat(backtest): §2A combined portfolio backtest（vectorbt cash_sharing 聯合模擬）`（6 files、+649/−13）。

- `bawan/backtest/engine.py`：`run_combined_backtest`——`from_signals(cash_sharing=True, group_by=True, size_type="percent")`；
  per_symbol_trades 自 trades Column value_counts。
- `bawan/backtest/service.py`：`backtest_portfolio` 新增 `mode` 引數，**預設改 "combined"＝刻意行為變更**
  （plan §114 裁示）；"independent" 保留舊路徑逐字不動；invalid mode 於 fetch 前 raise ValueError。
- 聯合路徑自建 bounded gather（`gather_bounded` 以 BacktestResult 型別過濾、無法承載 (close, entries, exits) 三元組）；
  union-index 對齊、缺日 NaN/False。
- `bawan/backtest/tools.py` docstring 改寫雙模式語意；**無新工具**（工具總數 241 不變）。
- 舊測試 6 處顯式遷移 `mode="independent"`；新測試 tests/backtest/test_combined_backtest.py 20 支。
- 行為變更記錄三處：tool docstring＋spec note＋本 ledger。
- Gates（commit 時）：backtest 327 passed、contract 934 passed、lint-imports 11 kept、ruff 與 HEAD 基線同數（10 既存）。

## §2B — 組合最佳化（PyPortfolioOpt 逆向移植）

**Commit: 1356f05** `feat(portfolio): §2B 組合最佳化工具（PyPortfolioOpt 逆向移植）`（14 files、+684/−20；原 031bf48 amend 收錄 stock-analysis symbol 引數名修正）。

Spec: `bawan.taalgo.portfolio-optimizer-reverse`（type=requirement；sources 逆向引用
`stock/PyPortfolioOpt/pypfopt/` 下 base_optimizer/expected_returns/hierarchical_portfolio/
efficient_frontier/risk_models，digest 慣例照舊）。使用者 confirm gate 透過後開工。

- 新 extra `[portfolio-opt]`（pypfopt，pyproject.toml optional-dependencies）。
- `bawan/portfolio/optimizer.py`：薄封裝四目標——`max_sharpe`／`min_volatility`／
  `efficient_risk`（需 target_volatility，年化）／`hrp`（HRPOpt）。
  **HRP linkage scipy shim**：scipy 新版 linkage method 常數與 pypfopt 1.6.0 不相容，
  shim 注入精確值修復（test_optimizer 內記錄）。
- `bawan/portfolio/service_optimizer.py`：`PortfolioService.optimize_portfolio`——
  `_resolve_tickers` 非同步（省略 tickers 改用 portfolio_name 持倉，≥2 支）、
  `MIN_PRICES_ROWS` 價格列數門檻（不足 raise ValueError）、
  回傳 `{objective, weights, diagnostics, resolved_tickers, window:{start,end}}`。
- `bawan/portfolio/tools.py`：`portfolio_optimize` 工具（bawan/portfolio/tools.py:382）——
  payload 加 `status="success"`、例外一律 `{"status":"error", ...}`（不露堆疊，plan §32 要求）；
  `_optimizer_extra_available()` 缺席契約照 backtest 前例（零註冊＋一句警告）。
- 測試 4 新檔 11 支：test_optimizer.py（8，含 HRP shim）、test_service_optimizer.py
  （1，tmp_path file-based sqlite engine）、test_tools_availability.py（2，monkeypatch＋caplog）、
  test_tools_optimizer.py（1）。tests/portfolio/ 全目錄 **505 passed**。
- 契約測試更新：tests/macro/test_tools_registration.py 241→243（§2B+§2C 合計）；
  tests/portfolio/test_tools.py `_EXPECTED_TOOL_NAMES` +1（21→22）。
- 檔案收尾（含 §2C 延後部分）：README 243 計數＋工具表（portfolio 21→22、technical 8→9）；
  skills/bawan-mcp.md 七處（:3/:141 計數、索引 10=15/11=22、章節頭、technical_resample＋
  portfolio_optimize 條目）；skills/bawan-stock-analysis.md Step 2 resample 段＋組合層延伸段。
- Gates（收尾全量）：**3170 passed / 221 deselected / 1 xfailed**（213s）；
  lint-imports **11 kept / 0 broken**；ruff check 新檔 6 支全 clean（24 errors 全屬既有基線 21 檔，
  HEAD 前例不加 noqa）；ruff format 10 files already formatted。

## §2C — OHLCV 重取樣（W/ME 週月線）

**Commit: cb9ad0f** `feat(technical): §2C OHLCV 重取樣工具（W/ME 週月線）`（8 files、+504/−9）。

- `bawan/technical/resample.py`：重取樣核心——freq 白名單 `"W"`（週）／`"ME"`（月末）；
  空桶 drop；非法 freq raise ValueError。
- `bawan/technical/resample_tools.py`：`technical_resample(symbol, freq="W", start_date=None, end_date=None)`
  （bawan/technical/resample_tools.py:33）——日期 "YYYY-MM-DD" 含端點、預設近 default_days 天；
  回傳 status/symbol（upper-case）/freq/...；錯誤回 error payload。
- `bawan/technical/service.py`＋`__init__.py` wiring（無 extra 依賴， always registered）。
- 測試 tests/technical/test_resample.py 21 支；contract init＋registration 計數更新。
- Gates（commit 時）：test_resample 21 passed；lint-imports 11 kept；ruff 新檔全 clean。
- 檔案更新延至 §2B 收尾一併落地（README/skills 計數 243 一次到位）。

## verify_citations

- Full verify（2026-12-18，§2B 收尾）：**276/276 = 100%**，0 bad。
- 修過 2 個 digest drift（合法演進）：
  - `bawan.taalgo.combined-portfolio-backtest` → engine.py 363-442（§2A 實作後行號位移）。
  - `bawan.taalgo.grid-slippage-fix` → engine.py 454-574。
- ⚠️ 教訓：verify 前必須 `store_open(sourceRoot=stock)`，否則 root 錯誤全滅。

## 收尾（integrator）

- [x] README 工具數 241→243；portfolio 21→22；technical 8→9（backtest 12 不變）
- [x] skills/bawan-mcp.md 兩新條目＋索引/章節頭/計數七處
- [x] skills/bawan-stock-analysis.md Step 2 resample＋組合層延伸段
- [x] ../bawan/FEATURE-MAP.md N 節（Phase 2 三段）
- [x] 全量 gates：suite 3170 passed＋lint-imports 11 kept＋ruff changed 全綠＋verify_citations 276/276
- [x] commits：b63a49a（§2A）、1356f05（§2B，含 symbol 引數名修正 amend）、cb9ad0f（§2C）——zh-TW conventional、direct master
- [x] bawan.db 未入版控（untracked，慣例）
- [x] live probe（portfolio_optimize＋technical_resample 實際回應）——見下方 probe 段

## Live probe（2026-12-18，真實 TWSE API＋bawan.db）

- `technical_resample(symbol="2330", freq="W", start_date="2026-01-01")` → success，50 根週K；
  首根 2026-01-04（pandas W-SUN 錨點慣例）、末根 2026-12-20；OHLCV 聚合正確。
  ⚠️ 首次預設窗 W 呼叫逾時（25s timeout，疑似冷快取＋長窗 fetch），重試即過——非程式缺陷，記錄為 transient。
- `technical_resample(freq="ME")` → success，13 根月K；非法 freq "X" →
  `{"status":"error","error":"Unsupported freq 'X'; allowed: W, ME"}`。
- `portfolio_optimize(["2330","2454","2881"], max_sharpe)` → success：weights 2330=0.093/2454=0.817/2881=0.090，
  sharpe 2.46；HRP → weights 0.361/0.094/0.545，vol 0.319（低於 max_sharpe 的 0.613，風險分散效果可見）。
- 錯誤路徑：單一代號 → "At least two tickers are required"；兩代號含無效 "99999" →
  "no price history for 99999"。均為 error payload、無堆疊外洩（plan §32 要求達成）。
- `window` 回傳 null/null 為設計行為：僅 echo 呼叫端傳入的 start/end（未傳＝服務端預設窗）。