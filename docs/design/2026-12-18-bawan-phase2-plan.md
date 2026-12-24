# Phase 2 實施計畫 — 2a 合併式組合回測＋2b PyPortfolioOpt 最佳化＋2c 多時間框架 resample

- 日期：2026-12-18
- 權威來源：`../../../docs/design/2026-12-18-bawan-ta-algo-roadmap-plan.md` §4 Phase 2（使用者裁決 m15401 全數拍板）
- 基準：master 512d5e5、241 tools、suite 3107 passed/221 deselected/1 xfailed、verify_citations 275/275
- Spec 節點現況（wagui store root=`stock/.wagui/stores/bawan`）：`bawan.taalgo.combined-portfolio-backtest`、`bawan.taalgo.portfolio-optimizer`、`bawan.taalgo.resample` 三節點**已存在且 confirmed**（使用者裁示 m15494）；body 為 umbrella 級，實作細節以本計畫＋spec note 沉澱。2b 另需**逆向 spec 新節點**（roadmap：「先做逆向 spec 再實作」）。
- 外部證據：PyPortfolioOpt v1.6.0 已 shallow-clone 至 `stock/PyPortfolioOpt`（tag v1.6.0，detached；sibling-repo 慣例照 maverick-mcp）。依賴可安裝性已實測：`uv pip compile` 解析成功（cvxpy/scs/osqp/clarabel/qdldl/sparsediffpy/scikit-base 均有 cp313 wheel；scipy 1.18.1、scikit-learn 1.10.0 已在 .venv）。

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 交付 Phase 2 三項：合併式組合回測（2a）、PyPortfolioOpt 組合最佳化（2b）、多時間框架 resample（2c），全部經既有 gates 全綠後入 master。

**Architecture:** engine/service/tools 三層照既有 domain 慣例（engine 純計算、service 帶 IO seam、tools 薄殼＋error payload）；2b 走 availability contract（extra 缺席→零工具＋一句 warning）；2b 逆向 spec 先行＋使用者 confirm gate，2a/2c 節點已 confirmed 可先行。

**Tech Stack:** Python 3.13、vectorbt 1.2.2（既有）、pandas 3.1.2（原生 resample）、PyPortfolioOpt 1.6.0（新 extra `[portfolio-opt]`）、import-linter、pytest、uv。

**Spec:** wagui store `stock/.wagui/stores/bawan` 節點 `bawan.taalgo.combined-portfolio-backtest`／`bawan.taalgo.portfolio-optimizer`／`bawan.taalgo.resample`（均 confirmed）＋roadmap §4 Phase 2＋本計畫 §2A/§2B/§2C。

## Global Constraints

- 全量 suite 須 `PATH=$PWD/.venv/bin:$PATH` 執行；gates＝全量 suite＋lint-imports＋ruff check/format(changed)＋verify_citations＋live probe 全綠後才回報（roadmap 收尾固定動作）。
- commits：zh-TW conventional、direct-to-master（session 慣例）；bawan.db 不入版控。
- spec 寫入只走 wagui store API；confirmed 節點不改 body 只追加 note（先例 grid-slippage-fix）。
- 新工具不得引入跨域 import（import-linter 契約全 kept）；2b 缺席時零工具註冊。
- 測試全部 offline（fake seam／合成資料）；不打真實 API。

## Review Focus（spec 暗示但無任務測試覆蓋、最可能咬人的輸入）

1. `backtest_portfolio` 舊呼叫端（未傳 mode）→ 預設變 combined 是**刻意行為變更**：舊測試全部顯式遷移到 independent，並在 tool docstring＋spec note＋ledger 三處記錄（§2A 測試＋spec note 步驟）。
2. 合併回測中某 symbol 資料不足/訊號全空 → 不得炸整座回測：per-symbol failure 隔離進 failures 清單（沿用既有 PortfolioBacktestFailure 模式，§2A 測試）。
3. resample 非法 freq（如 "M"、"D"、"5min"）→ ValueError 列白名單，不得 silently 接受 pandas-3 已棄用 alias（§2C 測試）。
4. portfolio_optimize 輸入 ticker 含無效程式碼/歷史不足 → error payload（{"status":"error",...}），不得露出未捕捉例外堆疊（§2B 測試）。
5. pypfopt 缺席環境（未裝 extra）→ 零工具註冊＋一句 warning，server 正常啟動（可用性契約測試，照 tests/backtest/test_tools_availability.py 模式）。

---

## §2A 合併式組合回測（combined portfolio backtest）

### 設計
- **engine.py 新函式** `run_combined_backtest(close: pd.DataFrame, entries: pd.DataFrame, exits: pd.DataFrame, *, size: float, settings: BacktestingSettings | None = None) -> CombinedBacktestResult`：
  - 輸入：2D `close`（index=DatetimeIndex、columns=symbols）＋同形 `entries`/`exits`（bool）；純計算、無 fetching（mirror 既有 `run_backtest` engine.py:303 的「frame 為唯一真相」原則）。
  - vectorbt：`Portfolio.from_signals(close=..., entries=..., exits=..., init_cash=settings.initial_capital, fees=settings.fees, slippage=settings.slippage, freq="D", cash_sharing=True, group_by=True, call_seq="auto", size_type="percent", size=size)`（close 收 2D 為 roadmap §1 評測 #3 已驗證的原生能力）。
  - **Sizing 裁決（實作時以 golden probe 釘死語義並寫進 spec note）**：`size_type="percent"`、`size=position_size`（每次進場佔當下總資產比例；自擴充套件、不會因陳舊現金額超買）。vectorbt 順序消耗現金的填單語義以 probe fixture 記錄。
  - 回傳 `CombinedBacktestResult`：合併淨值曲線（內部用）＋stats（自合併 equity curve 匯出：total_return、sharpe、max_drawdown——**不再**是逐 symbol 平均）。
- **types.py 新型別**：`CombinedPortfolioBacktestMetrics`（symbols_tested、total_return、sharpe、max_drawdown、total_trades、per_symbol_trades: dict[str,int]）＋result 包封（含 failures 清單，沿用 `PortfolioBacktestFailure` 模式）。
- **service.py:343 `backtest_portfolio` 加 `mode: str = "combined"` 引數**（預設 combined＝**行為變更**，roadmap §6 風險表已裁示「spec 記錄行為變更」）：
  - `combined`：gather 各 symbol frame（沿用既有 bounded gather）→ union index 對齊（reindex，缺日留 NaN；entries/exits 缺日 False）→ 逐 symbol 產生 signals（沿用既有 generate_signals 路徑）→ `run_combined_backtest` → stats 自合併曲線。
  - `independent`：既有路徑**原樣保留**（逐 symbol 獨立回測＋平均聚合）。
  - mode 非法值 → ValueError（tool 層轉 error payload）。
- **tools.py:215 `backtesting_backtest_portfolio` 加 `mode: str = "combined"`**＋docstring 更新（現 docstring 明言 independent 語義，須改寫為雙模式說明）。

### 測試（tests/backtest/）
- [ ] 既有 `backtest_portfolio` 測試補 `mode="independent"` 顯式傳參（行為變更雙軌）。
- [ ] 新 combined 測試（offline fake frames）：
  - 兩 symbol 已知 signals → total_return 等於合併曲線匯出值（**非**平均）；max_drawdown 為聯合曲線值。
  - per_symbol_trades 計數正確。
  - sizing probe：單 symbol 進場後現金佔比符合 percent 語義（golden fixture）。
  - mode 驗證錯誤路徑。
  - 某 symbol 資料不足/訊號全空 → 進 failures 清單、不炸整座回測（Review Focus #2）。
- registration contract：無新工具（既有工具加引數），`tests/contract` 各 TOOLS set 測試不受影響；`backtesting_backtest_portfolio` 簽名變更若有 contract 測試引用須同步。

### Spec 動作
- `bawan.taalgo.combined-portfolio-backtest`（confirmed）追加 review note：記錄 sizing 裁決（percent/cash_sharing=True）、mode 預設變更、stats 匯出來源變更。**不重過 gate**（先例：grid-slippage-fix re-point＋note）。

## §2B portfolio_optimize（PyPortfolioOpt）

### 前置 gate（roadmap 明令：逆向 spec 先行）
1. 新 spec 節點 `bawan.taalgo.portfolio-optimizer-reverse`（type=requirement、status=under_review）：逆向 pypfopt 四最佳化器語義——`EfficientFrontier`（max_sharpe/min_volatility/efficient_risk）＋`HRPOpt`（hrp）＋`expected_returns`（historical_returns 預設）＋`risk_models`（sample_cov 預設）＋`base_optimizer`（clean/weight_bounds long-only 預設）。sources 引用 `stock/PyPortfolioOpt/pypfopt/` 下對應檔案（digest 慣例照舊）。
2. `verify_citations` 全綠 → **使用者 confirm gate**（節點轉 confirmed 後才實作 2b）。2a/2c 節點已 confirmed，**不受此 gate 阻塞**，可先行。

### 設計
- **pyproject**：新 extra `[portfolio-opt]` = `PyPortfolioOpt>=1.6.0`（optional-dependencies 格式照 `[indicators]`/`[backtesting]` 註解模式）。**uv.lock relock**（網路現已可用——同時清掉 Phase 1 遺留「uv.lock 未 relock」）：`uv lock` 只更新 lockfile；.venv 套裝用 `uv pip install PyPortfolioOpt==1.6.0`（**不**用 `uv sync`，避免精確同步剔除草根外 pip 裝的 vectorbt 等）。
- **import-linter**：照 Phase 1a 先例（新 wrapper 模組未列層→不受約束、但不得反向 import 上層），portfolio layers 契約**不動**；optimizer.py 頂層僅 import pypfopt/pandas/numpy。
- **新檔 `bawan/portfolio/optimizer.py`**（純計算、無 IO）：
  - `is_available() -> bool`（import 探測，mirror `talib.is_available()` 模式）。
  - 四函式：`optimize_max_sharpe(returns, rf=0.0)`、`optimize_min_volatility(returns)`、`optimize_efficient_risk(returns, target_volatility)`、`optimize_hrp(returns)` → 各回 `(weights: dict[str,float], diagnostics: dict)`；內部 pandas→pypfopt 型別轉接、weights 正規化（和≈1）、long-only 預設（pypfopt 預設 weight_bounds=(0,1)）。
  - 頂層 `import pypfopt`（可用性 gate 在工具層，register 前先探測）。
- **新檔 `bawan/portfolio/service_optimizer.py`**（mixin，照 service_risk.py/service_watchlist.py 模式）：`PortfolioOptimizeMixin.optimize_portfolio(tickers, objective="max_sharpe", start_date=None, end_date=None, risk_free_rate=0.0, target_volatility=None)` → `_resolve_tickers`（service.py:322 既有）→ `market_adapter.get_price_history`（portfolio/market_adapter.py:100 既有 seam）→ returns DataFrame → dispatch optimizer 四函式 → `(weights, diagnostics)`。`PortfolioService` 組合新 mixin。
- **portfolio/tools.py**：新工具 `portfolio_optimize(tickers: list[str], objective: str = "max_sharpe", start_date: str | None = None, end_date: str | None = None, risk_free_rate: float = 0.0, target_volatility: float | None = None)`：
  - **可用性契約**（照 backtesting/tools.py:292 register 模式）：pypfopt 缺席 → 零工具註冊＋一句 warning；`efficient_risk` 缺 target_volatility → error payload。
  - 輸出 `{"objective":..., "weights": {...}, "diagnostics": {...}}`／錯誤 `{"status":"error","error":...}`（照既有 tool payload 慣例）。
- **objective 白名單**：`{max_sharpe, min_volatility, efficient_risk, hrp}`；非法值 → error payload（不炸 server）。

### 測試（tests/portfolio/）
- [ ] `test_optimizer.py`（offline、合成報酬資料）：weights 和≈1、非負（long-only）；max_sharpe 在合成資料上 sharpe ≥ min_volatility 版本；hrp weights 存在且合法；diagnostics 含 expected_return/volatility。
- [ ] 可用性契約測試（照 tests/backtest/test_tools_availability.py 模式）：pypfopt import 失敗 mock → 零工具註冊＋warning。
- [ ] service 測試：fake adapter 餵合成歷史 → optimize_portfolio 回傳結構正確；ticker 解析錯誤路徑（Review Focus #4）。
- [ ] tool 測試：照既有 portfolio tools 測試模式（configure fake service → payload 斷言）。

## §2C technical_resample（多時間框架）

### 設計
- **新檔 `bawan/technical/resample.py`**（純函式、無 IO）：
  - `resample_ohlcv(frame: pd.DataFrame, freq: str) -> pd.DataFrame`：
    - OHLCV 欄位驗證（缺欄 → ValueError；欄名大小寫慣例以 `_prepare_frame` 實際輸出為準，實作時核對並記錄）。
    - **freq 白名單 `{W, ME}`**（pandas-3 月別 alias；roadmap「日→週/月先行」）；其他 → ValueError（訊息列白名單）。
    - 聚合：Open=first、High=max、Low=min、Close=last、Volume=sum；空桶（無交易日）drop。
    - 空 frame → ValueError。
- **import-linter**：照 Phase 1a 先例，resample.py 零 bawan import → Technical layers 契約**不動**。
- **service 接縫**：`TechnicalService` 新方法 `get_resample(ticker, freq, start_date=None, end_date=None)` → 既有 fetch seam（PriceHistoryAdapter 復權 OHLCV）→ `resample_ohlcv`。技術域內閉環、**無跨域 import**。
- **新檔 `bawan/technical/resample_tools.py`**（照 ta_tools.py 模式：configure(service)/register(mcp)、read-only annotations、error payload）：工具 `technical_resample(symbol, freq="W", start_date=None, end_date=None)`；payload 格式跟隨既有 ta_tools 慣例（實作時核對 ta_tools.py:47 payload 形狀）。
- **technical/__init__.py wiring**：resample_tools 與 ta_tools 一同 configure＋register（無 extra gate——pandas 原生、零新依賴）。

### 測試（tests/technical/）
- [ ] `test_resample.py`：手算 fixture（已知日線 → 週線/月線 OHLCV 逐欄斷言）；空桶 drop；空 frame/非法 freq（含 "M"/"D"/"5min"）/缺欄錯誤路徑（Review Focus #3）。
- [ ] tool 測試：fake service（照 test_talib_tools.py 模式）→ payload 斷言。

## 執行順序與 gates

1. **2a**（spec 已 confirmed）→ TDD 實作 → commit `feat(backtest): 合併式組合回測 mode`。
2. **2c**（spec 已 confirmed）→ TDD 實作 → commit `feat(technical): technical_resample 多時間框架聚合`。
3. **2b 逆向 spec** → verify_citations 全綠 → **使用者 confirm gate** → 透過後實作 → commit `feat(portfolio): portfolio_optimize PyPortfolioOpt 最佳化`（連 pyproject/uv.lock）。
4. 每步 gates：全量 suite（PATH=$PWD/.venv/bin:$PATH）＋`lint-imports`＋ruff check/format（changed files）全綠才 commit；2b 完成後 `verify_citations` 全量＋live probe（新工具回應）。
5. **收尾固定動作**：README 工具計數 241→243（+portfolio_optimize +technical_resample）＋工具表；skills/bawan-mcp.md 新條目＋計數；skills/bawan-stock-analysis.md 組合最佳化/resample 段；`bawan/FEATURE-MAP.md` 補記；prompts.py 不改（無 exhaustive 清單，Phase 1 先例）；registry SOURCE_TAGS 已含 bawan.portfolio/bawan.technical→不改；ledger 新檔 `../../../docs/design/2026-12-18-bawan-phase2-ledger.md`；zh-TW conventional commits。
6. 工具數影響面：grep tests/ 各 domain TOOLS set 斷言（tests/contract/test_market_simple.py:84 等）逐一更新。

## 風險（照 roadmap §6 對應）

| 風險 | 緩解 |
|------|------|
| `backtest_portfolio` 預設改 combined → 舊測試漂移 | independent 模式保留＋測試雙軌（§2A）；spec note 記錄行為變更 |
| cvxpy 安裝重量/衝突 | optional extra 隔離；缺席契約零工具；lint-imports 防跨棧 |
| pypfopt 最佳化器數值不穩定（求解器差異） | 測試用寬容差＋合成資料；diagnostics 輸出前緣資訊供人工判讀 |
| resample pandas-3 alias 漂移（M→ME 等） | 白名單＋ValueError 明示；測試釘住 alias |
| vectorbt cash_sharing 填單語義不透明 | golden probe fixture 釘死＋spec note 記錄 |

---

*執行紀律（wg-implement 原則借用）：spec 寫入只走 store API；gates 全綠或 blocked；spec 問題 → under_review＋note、永不 silently workaround；每 sub-phase 一筆 ledger；artifacts 入 commit。*