# Phase 3 實施計畫 — 3a 因子工具包＋3d 排程系統＋3c 選擇權 IV/Greeks

- 日期：2026-12-18
- 權威來源：`../../../docs/design/2026-12-18-bawan-ta-algo-roadmap-plan.md` §4 Phase 3（使用者裁決 m15401 全數拍板；3b 盤中即時暫緩、不建 spec）
- 基準：master 1356f05、243 tools、suite 3170 passed/221 deselected/1 xfailed、verify_citations 276/276
- Spec 節點（wagui store root=`stock/.wagui/stores/bawan`）：`bawan.taalgo.factor-toolkit`、`bawan.taalgo.task-scheduler`、`bawan.taalgo.options-iv-greeks` 三節點**已存在且 confirmed**；body 為 umbrella 級，實作細節以本計畫＋spec note 沉澱。
- 外部證據：`bawan/p2e-options-dataprobe.md`（2026-12-18 探測）——FinMind `TaiwanOptionDaily` 免費層可取（6,660 列/日、settlement 齊備）；TAIFEX 既有整合 10 模組可直接用（`daily_market_report.get_daily_options_market_report`、`options_analytics.get_options_delta` 官方 delta 交叉驗證）。**探測結論：完整 IV 曲面可交付，降級預案不觸發。**
- ⚠️ 探測更正：spec body 稱「BSM 引擎（已存在）」——實測 repo **無任何 BSM/Black-Scholes 模組**（grep `black_scholes|norm.cdf|scipy.stats` 零命中）。3c 需自建 **Black-76** 引擎（TAIFEX 期權標的為 TX 期貨，正確模型為 Black-76 非 BSM）；scipy 已在 .venv（vectorbt 引入）。

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:test-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 交付 Phase 3 三項：因子分析工具包（3a）、cron 排程系統（3d）、選擇權 IV/Greeks 分析（3c），各自獨立 gate 全綠後入 master，順序 3a→3d→3c。

**Architecture:** 3a 新 domain `bawan/factor/`（engine 純計算、service 帶 IO seam、tools 薄殼），零執行期依賴（pandas/numpy 純實作，方法論逆向自 alphalens-reloaded）；3d `bawan/platform/scheduler.py`＋availability contract（apscheduler 缺席→零工具）；3c `bawan/derivatives/options/` 新子包（Black-76 引擎＋IV solver＋Greeks），接既有 TAIFEX 日行情，官方 delta 交叉驗證。

**Tech Stack:** Python 3.13、pandas 3.1.2、numpy、scipy（BrentQ IV solver；已在 .venv、列為直接依賴）、APScheduler（新 extra `[scheduler]`）、import-linter、pytest、uv。

**Spec:** wagui store `stock/.wagui/stores/bawan` 節點 `bawan.taalgo.factor-toolkit`／`bawan.taalgo.task-scheduler`／`bawan.taalgo.options-iv-greeks`（均 confirmed）＋roadmap §4 Phase 3＋本計畫 §3A/§3D/§3C。

## Global Constraints

- 全量 suite 須 `PATH=$PWD/.venv/bin:$PATH` 執行；gates＝全量 suite＋lint-imports＋ruff check/format(changed)＋verify_citations＋live probe 全綠後才回報（roadmap 收尾固定動作）。
- commits：zh-TW conventional、direct-to-master；bawan.db 不入版控。
- 每項獨立 gate：3a 綠→commit→3d→綠→commit→3c→綠→commit（roadmap：每項獨立 gate）。
- spec 寫入只走 wagui store API；confirmed 節點不改 body 只追加 note。
- 新工具不得引入跨域 import（import-linter 契約全 kept）；availability contract 照 tests/portfolio/test_tools_availability.py 前例。
- 測試全部 offline（fake seam／合成資料）；不打真實 API（live probe 除外，probe 為手動收尾動作）。
- 新工具計數：243 → 3a +3 ＝ 246 → 3d +4 ＝ 250 → 3c +2 ＝ 252（registration contract 測試同步）。

## Review Focus（spec 暗示但無任務測試覆蓋、最可能咬人的輸入）

1. **3a 因子面板含 NaN/重複 (ticker,date)**：IC 計算須 dropna 對齊、重複鍵須明確裁決（保留後值或報錯）——測試釘死。
2. **3a 前視報酬跨邊界**：最後 h 日無前視報酬 → 該日不進 IC 序列，不得 silently 填 0。
3. **3d cron 表示式非法**（如 `@everybogus`）→ error payload，不得炸 server；排程執行期例外 → 記錄進 job 狀態、不中斷排程器。
4. **3d 同名 job 重複 add** → 明確裁決（覆蓋或 ValueError）——測試釘死。
5. **3c OTM 選擇權無 IV 解**（權利金 < 內含價值或完全無時間價值）→ 回傳 null＋reason，不得擲未捕捉例外；T≤0（到期日）→ error payload。
6. **3c 標的期貨價 F 缺失**（非交易日/資料延遲）→ error payload 指明缺哪一輸入。
7. **3a/3c 數值正確性以封閉解驗證**：IC 用已知合成面板手算對照；Black-76 用 put-call parity＋known IV round-trip（price→IV→price）釘死。

---

## §3A 因子分析工具包（factor toolkit）

### 設計（方法論逆向自 stefan-jansen/alphalens-reloaded；零執行期依賴）
- **新 domain `bawan/factor/`**：`types.py`／`engine.py`（純計算）／`service.py`（IO seam：價格面板向 market_data 既有 bounded gather 取用）／`tools.py`（薄殼＋error payload）。
- **輸入契約**：factor panel 以 records 傳入 `[{ticker, date, value}, ...]`（JSON 原生）；cell 上限 50,000 → 超限 error payload。價格向內由 service 向 market_data 取 close 面板（既有 seam），封閉區間裁決同 screener 慣例。
- **engine.py 純函式**（全部吃 `factor: pd.DataFrame`（index=date、columns=ticker）＋`close: pd.DataFrame` 同構）：
  - `forward_returns(close, horizon)` → `close.shift(-h)/close - 1`（最後 h 日自然 NaN，不進統計）。
  - `information_coefficient(factor, fwd)` → 逐日 Spearman rank corr 序列＋summary：ic_mean、ic_std、**icir = mean/std**、t-stat、覆蓋率（有效日數/請求日數）。
  - `quantile_returns(factor, fwd, n_quantiles=5)` → 逐日按因子值分桶、各桶前視報酬均值＋**spread = top − bottom**；nan 桶跳過。
  - `factor_decay(factor, close, horizons=[1,5,10,21])` → 各 horizon 的 ic_mean/icir 曲線（衰減表）。
  - `rank_autocorrelation(factor, periods)` → 相鄰 rebalance 期權重 rank 相關（turnover 代理：1 − autocorr）。
- **tools.py 3 支**：
  - `factor_ic(records, horizon=5)` → IC 序列＋summary（decay 以多 horizon 呼叫實現，不另設工具）。
  - `factor_quantile_returns(records, horizon=5, n_quantiles=5)` → 分桶報酬＋spread。
  - `factor_turnover(records, periods=1)` → rank autocorr＋turnover。
- registration contract：243→246；`tests/macro/test_tools_registration.py`＋`tests/portfolio/test_tools.py` 的 _EXPECTED 同步。

### 測試（tests/factor/）
- [ ] engine：合成面板（兩 ticker、已知因子值）手算 IC/spread/turnover 對照（封閉解或手工 golden）。
- [ ] NaN/重複鍵/單調性裁決路徑（Review Focus #1、#2）。
- [ ] 超限 cell 數、非法 horizon（≤0）、n_quantiles<2 → error payload。
- [ ] service：fake market_data seam（不打真實 API）；ticker 無價格 → 該 ticker 進 skipped 清單不炸全組。
- [ ] tools：error payload 契約（status="error"）＋docstring 齊。
- [ ] registration contract 246。

---

## §3D cron 排程系統（task scheduler）

### 設計
- **`bawan/platform/scheduler.py`**：APScheduler `BackgroundScheduler` 延遲啟動（首次 add_job 時 start）；job registry（name → cron、task、args、status、last_run/last_error）；task registry：具名可呼叫任務，先註冊 `noop`（探針）＋既有可呼叫服務函式白名單（如 screener 執行、followup 檢查——以既有 service 函式為限，不新造分析邏輯）。
- **裁決**：同名 add → ValueError（不靜默覆蓋，Review Focus #4）；cron 非法 → ValueError；job 執行期例外 → 寫進 job.last_error、排程器 continues。
- **持久化**：in-memory 為準＋可選 JSON 快照（data dir `scheduler_state.json`，重啟還原 job 定義不還原執行歷史）——最小實作，先 in-memory，快照列為 note 記錄的延伸項。
- **availability contract**：apscheduler 缺席（未裝 extra `[scheduler]`）→ 零工具註冊＋一句 warning（照 portfolio-opt 前例）；`pyproject.toml` 新 extra。
- **tools.py 4 支**：`scheduler_add_job(name, task, cron, args={})`、`scheduler_list_jobs()`、`scheduler_remove_job(name)`、`scheduler_run_now(name)`（手動觸發、同步回傳結果/錯誤）。
- registration contract：246→250（有 extra 時）。

### 測試（tests/platform/test_scheduler*.py）
- [ ] add/list/remove/run_now happy path（fake task、cron `* * * * *`、不真等）。
- [ ] 非法 cron、同名重複 add、remove 不存在、run_now 不存在 → error payload（Review Focus #3、#4）。
- [ ] task 執行期例外 → last_error 記録、list_jobs 仍正常。
- [ ] availability contract：monkeypatch 缺席 → 零工具＋warning。
- [ ] registration contract 250。

---

## §3C 選擇權 IV/Greeks（options implied volatility & Greeks）

### 設計
- **新子包 `bawan/derivatives/options/`**：`engine.py`（Black-76：pricer、`implied_vol`（BrentQ、bisection  fallback）、Greeks delta/gamma/vega/theta/rho 封閉解）＋`service.py`（接 TAIFEX `get_daily_options_market_report` 鏈快照＋`get_options_delta` 官方 delta）＋`tools.py`。
- **scipy 升為直接依賴**（pyproject 明列；已透過 vectorbt 在 .venv）。
- **IV solver 裁決**：BrentQ on f(σ)=price(σ)−market；bracket [1e-4, 5.0]；無解（OTM 時間價值不足）→ `iv=None`＋reason；round-trip price→IV→price 誤差 <1e-8 為測試斷言。
- **tools.py 2 支**：
  - `options_iv_greeks(underlying, strikes?, ...)` — 單契約：輸入 F/K/T/r/type/市價（或給定 IV）→ Black-76 理論價＋全套 Greeks；市價模式另回傳解出的 IV。
  - `options_iv_surface(date)` — 指定日 TX 選擇權鏈快照 → 逐履約價 IV 表（smile）＋ATM IV＋官方 delta 交叉驗證欄位（roadmap 指定驗證路徑）；無成交契約 naturally 跳過（探測報告：settlement>0 才計）。
- registration contract：250→252。

### 測試（tests/derivatives/test_options*.py）
- [ ] Black-76 封閉解：已知引數手算 golden（call/put parity：C−P＝disc×(F−K)）。
- [ ] IV round-trip：任意合法引數 price→IV→price <1e-8。
- [ ] OTM 無解、T≤0、F/K 非法 → error/null payload（Review Focus #5、#6）。
- [ ] Greeks 極限：深 ITM delta→±1、gamma 對稱、vega>0。
- [ ] service：fake TAIFEX seam；官方 delta vs 計算 delta 交叉驗證欄位存在且誤差小（合成資料）。
- [ ] tools：error payload 契約＋docstring；registration contract 252。

---

## 收尾固定動作（每項完成時）
1. 全量 suite＋lint-imports＋ruff check/format(changed) 全綠。
2. verify_citations（先 `wagui_wg_store_open root=stock/.wagui/stores/bawan`）。
3. live probe（手動：實際呼叫新工具一次、記錄回應）。
4. spec note 追加實作裁決（不改 body）。
5. ledger 追加（`../../../docs/design/2026-12-18-bawan-phase3-ledger.md`）。
6. zh-TW conventional commit、direct-to-master。