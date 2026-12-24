# Phase 3 ledger — §3A 因子分析工具包

Plan: ../../../docs/design/2026-12-18-bawan-phase3-plan.md（§3A/§3D/§3C，權威）。
Roadmap: ../../../docs/design/2026-12-18-bawan-ta-algo-roadmap-plan.md §4 Phase 3。
Spec nodes（store root=stock/.wagui/stores/bawan，均 confirmed）：
`bawan.taalgo.factor-toolkit`（§3A，本段）。
User authorization: 「按照你的建議進行 Phase 3」（2026-12-18）。
Baseline: master cb9ad0f＋§2B 1356f05（Phase 2 收尾後）、243 tools、suite 3170 passed/221 deselected/1 xfailed。

## §3A — 因子分析工具包（alphalens-reloaded 逆向移植）

**Commit: d2b12fc** `feat(factor): §3A 因子分析工具包（alphalens-reloaded 逆向移植）`。

Spec: `bawan.taalgo.factor-toolkit`（type=requirement；sources 逆向引用
`stock/alphalens-reloaded/alphalens/` 下 performance.py、utils.py，digest 慣例照舊）。

- 新 domain `bawan/factor/`：`engine.py`（純計算）／`service.py`（IO seam）／`tools.py`（薄殼）／
  `__init__.py`（register_tools；無 extra 依賴、恆註冊——與 backtest/portfolio-opt 的 availability guard 不同，
  因純 pandas/numpy 實作無重依賴）。plan 原列 `types.py` 未建：工具回傳純 dict（portfolio tools 前例），
  無 payload models 需求。
- `engine.py` 純函式（吃 factor/close 同構面板）：
  - `forward_returns(close, horizon)`：`close.shift(-h)/close − 1`；horizon 驗證（int、≥1、非 bool）→ ValueError。
  - `information_coefficient(factor, fwd)`：逐日截面 Spearman（rank+np.corrcoef；pairwise NaN 跳過、
    有效 <2 或 rank 變異 0 之日不計）；回傳 series/ic_mean/ic_std(ddof=1)/icir/t_stat/coverage；
    ic_std=0 → icir/t_stat=None。
  - `quantile_returns(factor, fwd, n_quantiles=5)`：rank-based bucket=floor(pos×nq/n_valid)；
    n_quantiles<2 → ValueError；有效觀察 < n_quantiles 之日跳過；spread = top − bottom。
  - `factor_decay(factor, close, horizons)`：各 horizon ic_mean/icir（重用 information_coefficient）。
  - `rank_autocorrelation(factor, periods)`：相鄰期截面 rank 相關（turnover 代理）。
- `service.py` `FactorService(market_data)`：
  - `_build_panel`：records 驗證（dict/ticker/date/value 型別、finite、50,000 cell 上限 MAX_FACTOR_CELLS）；
    重複 (ticker, date) keep-last；所有驗證失敗一律 ValueError（noqa: TRY004 記錄契約）。
  - `_fetch_close`：逐 ticker `get_price_history(ticker, start, end)`（PriceHistoryAdapter 介面）；
    無 Close 欄/空 frame → skipped_tickers；全部缺席 → ValueError。
  - `analyze_ic`／`analyze_quantile_returns`：fwd=forward_returns(close, horizon).reindex(factor.index)。
  - `analyze_turnover`：純因子統計、不取價格。
- `tools.py` 3 支（module-level `_service` seam＋configure/_require_service，portfolio tools 前例）：
  `factor_ic(records, horizon=5)`／`factor_quantile_returns(records, horizon=5, n_quantiles=5)`／
  `factor_turnover(records, periods=1)`；皆 read-only annotations；任何失敗轉 {"status":"error"}
  （noqa: BLE001 記錄契約）。
- 接線：`bawan/platform/registry.py` SOURCE_TAGS 加 `"bawan.factor": frozenset({"twse","tpex"})`；
  discover_tool_modules 自動掃描生效。registration contract 243→246
  （tests/macro/test_tools_registration.py:58 同步）。
- 檔案：README 246＋分類總覽 factor 列；skills/bawan-mcp.md 246＋索引 15 列＋「## 15. 因子分析（3 支）」；
  FEATURE-MAP O 節。

### 測試（tests/factor/ 33 支）

- test_engine.py 14：手算 golden（IC/spread/turnover）、NaN pairwise、零變異、shape mismatch、
  空面板、非法 horizon/n_quantiles/periods。
- test_service.py 12：fake market_data seam（不打真實 API）；面板驗證路徑；skipped_tickers；
  全部無價格 ValueError；cell 上限。
- test_tools.py 7：error payload 契約、configure 缺失 RuntimeError、docstring 齊。
- 測試資料教訓（記錄）：截面統計需 ≥2 ticker——單 ticker rank 變異 0 → autocorr/IC=None；
  首跑 2 failed 因此修正。

### Gates（commit 時）

- 全量 suite：**3203 passed**／221 deselected／1 xfailed（+33）。
- lint-imports：11 kept／0 broken。
- ruff check（bawan/factor/＋tests/factor/）：All checks passed；ruff format：8 files formatted。
  （全域 ruff 設定嚴格規則集；TRY004/BLE001 以 noqa＋理由記錄，照 portfolio/tools.py:414 前例。）
- verify_citations：**276/276 rate=1 badCount=0**（含 §3A spec 逆向引用）。
  修過 1 個合法 drift：`bawan.macro.twei-merge.docs-merge` 引用 bawan-mcp.md（1-2107→1-2169）＋
  README.md（1-270→1-271）——§3A 檔案更新所致，digest 已重新整理（spec review note 已記錄）。

### Live probe（/tmp/probe_phase3.py，真實 TWSE 價格）

5 ticker（2330/2454/2881/2317/2308）×78 日合成因子，走真實 PriceHistoryAdapter：

- `factor_ic(horizon=5)`：success——ic_mean 0.0309、ic_std 0.507、icir 0.061、t_stat 0.50、
  coverage 0.87、series 68 點、skipped_tickers []（合成噪聲因子，數值無意義、契約正確）。
- `factor_quantile_returns(horizon=5, n_quantiles=3)`：success——3 桶、spread −0.0029、days 68。
- `factor_turnover(periods=5)`：success——autocorr 0.052、turnover 0.948（合成 sine 因子預期高 turnover）。
- 錯誤路徑：空 records → `{"status":"error","error":"records must be a non-empty list"}`；
  無價格 ticker（99999）→ `no price history for any factor ticker`。

## §3D cron 排程系統（2026-12-18 完成）

spec `bawan.taalgo.scheduler`（confirmed）；源頭 maverick `platform.scheduler`＋twsemcp 無對應（新建）。
使用者裁示：最小可用（4 支工具）＋in-memory registry＋同步 task。

### 實作

- `bawan/platform/scheduler.py`（infra）：JobRecord dataclass＋SchedulerService——register_task 白名單
  （內建 `noop`；同名 ValueError／非 callable TypeError／async ValueError）、add_job（lazy
  _ensure_scheduler；misfire_grace_time=300、coalesce=True、max_instances=1；非法 cron ValueError）、
  remove_job/list_jobs/run_now/shutdown；task 例外吸收進 last_error（run_count+1），不炸排程器。
- `bawan/scheduler/`：`__init__.py`（configure(SchedulerService())＋register_tools）＋`tools.py`
  4 支 async tools（scheduler_add_job／list_jobs／remove_job／run_now；availability contract：
  is_available() False→零註冊＋一行 warning，portfolio-opt/backtest 前例；_service seam 供測試注入）。
- `bawan/platform/registry.py`：SOURCE_TAGS 加 `"bawan.scheduler": frozenset()`（空 tag＝不讀外部
  資料源；registry.py:167 空 tags 不傳 kwarg）——修 LookupError "bawan.scheduler has no entry in
  registry.SOURCE_TAGS"（build_server 全滅的根因）。
- `pyproject.toml`：`[project.optional-dependencies] scheduler = ["APScheduler>=3.11,<4"]`。
- 測試：tests/platform/test_scheduler.py 14 支＋test_scheduler_tools.py 9 支＝23 支；
  test_tools_registration.py:58 246→250。
- 工具總數 246→**250**；README（:14/:135/:167＋分類總覽表）、skills/bawan-mcp.md（:3＋索引列 16＋
  :142＋「## 16. 排程（4 支）」完整條目）、FEATURE-MAP P 節。

### 踩過修的 bug

- scheduler_add_job 回傳原 `{"status": "success", **job}`——job dict 內層 "status" 鍵覆蓋外層
  →改巢狀 `{"status": "success", "job": job}`。
- ruff：UP035（Callable→collections.abc）、TRY004（型別檢查改 TypeError，測試同步）、UP037、
  BLE001×4（noqa＋理由，照 factor/tools.py:55 前例）、RUF100（SLF001 noqa 移除——規則未啟用）；
  format 5 檔已 reformat。

### Gates（§3D）

- lint-imports：**11 kept / 0 broken**（platform 無 domain import 違規）。
- 全量 suite：**3226 passed** / 221 deselected / 1 xfailed（212s；較 §3A +23）。
- ruff check 新檔全 clean（registry.py:197 UP006 為既有基線）。
- verify_citations：**276/276 rate=1 badCount=0**。
  修過 1 個合法 drift：`bawan.macro.twei-merge.docs-merge` 引用 bawan-mcp.md（1-2169→1-2210）＋
  README.md（1-271→1-272）——§3D 檔案更新所致，digest 已重新整理（spec review note 已記錄）。
- live probe（/tmp/probe_scheduler.py，真實 APScheduler 路徑）：add→scheduled、list→count 1、
  run_now→result "noop"、run 後 status ok＋run_count 1＋last_run 時間戳；錯誤路徑全數正確
  （dup add "job already exists"、unknown task 附 registered list、unknown job "no such job"、
  remove 後再 remove 報錯、final list 清空）。

## §3C 選擇權 IV/Greeks（Black-76）（2026-12-18 完成）

spec `bawan.taalgo.options-iv-greeks`（confirmed）；源頭 maverick `derivatives/taifex/options_analytics.py`
Black-Scholes/Black-76 方法論逆向＋dataprobe（`bawan/p2e-options-dataprobe.md`）。使用者六裁決（m15494）：
**純 numpy 不引 scipy**（延緩 `[portfolio-opt]` 的 scipy 約束）。

### 實作

- `bawan/derivatives/options/`（新 domain，巢狀於 derivatives）：
  - `pricer.py` Black-76 純 numpy（norm_cdf/norm_pdf 用 math.erf、無 scipy）：`black76_price`
    （call/put 封閉式）＋`implied_volatility`（牛頓法＋二分保底、bracket [1e-6, 10]、無解 ValueError）
    ＋`greeks`（delta/gamma/vega÷100/theta 年化、解析式）＋`time_to_expiry_years`（日曆日/365）。
  - `service.py` OptionsService（純計算、無 I/O）：implied_volatility/greeks/iv_surface；
    DEFAULT_RATE=0.0175（dataprobe 未決事項 #1 建議值、可覆蓋）；MAX_SURFACE_ROWS=5,000；iv_surface
    逐列反解（settlement_price 優先、close 備援）＋summary（ATM call/put IV、均值、OI 加權、履約價區間），
    bad 列記 skipped；`_coerce_rate` 容納 float/str/None 利率 defensively。
  - `tools.py` 3 支——`options_implied_volatility`／`options_greeks`／`options_iv_surface`（皆唯讀、
    **純計算**吃呼叫端供給的報價列與標的期貨價、無外部資料源依賴；module-level `_service` seam＋
    configure＋_require_service；error payload 契約；恆註冊、無 extra 依賴）。
- 接線：`bawan/derivatives/__init__.py:29-32` register_tools 委派 `options.register_tools`——inherits
  SOURCE_TAGS `taifex` 標籤、**不加新 SOURCE_TAGS/SOURCES**（比照 research FinMind 先例、
  `tests/contract/test_tool_registration.py` 封閉 11 來源斷言不變）。
- 測試：tests/derivatives/options/（test_pricer put-call parity＋IV round-trip＋Greeks 有限差分對比＋輸入驗證；
  test_service IV/surface/rate coercion；test_tools 註冊＋契約）＝**65 支**；
  tests/macro/test_tools_registration.py:58 250→253。
- 工具總數 250→**253**；README（:14/:40/:135/:167/:173）、skills/bawan-mcp.md（:3 計數＋:41 索引列 9＋
  :143 型錄＋:1375「## 9. 期貨與選擇權（20 支）」完整條目）、FEATURE-MAP Q 節。

### 設計裁決與取捨

- **純計算、無 live fetch**：工具吃呼叫端供給的報價列與標的期貨價、無 I/O——correct by construction、
  免未驗證欄位形體風險。Live-fetch wrapper（FinMind TaiFineOptionDaily 直接資料餵入）列為 follow-up
  （dataprobe 已驗證 FinMind 免費層可用）。
- **IV 反解**：牛頓法主、二分保底（bracket [1e-6, 10]）；round-trip 精度 ~1e-16。
- **Greeks 驗證**：有限差分對比解析式、delta/gamma/vega/theta 全 match。

### Gates（§3C）

- lint-imports：**11 kept / 0 broken**（options 巢狀 derivatives、無 domain import 違規）。
- 全量 suite：**3291 passed** / 221 deselected / 1 xfailed（212s；較 §3D +65＝§3C 新增）。
- ruff check §3C 新檔全 clean；ruff format 11 files already formatted。
- verify_citations：**276/276 rate=1 badCount=0**（reverse_report＋verify_fail.mjs 雙確認）。
  修過 1 個合法 drift：`bawan.macro.twei-merge.docs-merge` 引用已更新至 skills/bawan-mcp.md（1-2246、
  digest df2f87bb…）＋README.md（1-272、digest 48151ae8…）——§3C 檔案更新所致。

## 收尾（Phase 3 完成）

Phase 3 三節全數落地：§3A 因子工具包（d2b12fc）、§3D cron 排程（125a69f）、§3C 選擇權 IV/Greeks（a351093）。
§3C 後續修復（5abfe19）：`options_iv_surface` 加 market_price 備援——消除「輸入鍵 market_price vs 輸出鍵 price」
不一致陷阱（單列僅供 price 時整條曲線被 skip、回 empty surface）；全量 suite 3291→**3292 passed**；
live probe 複驗 solved=472 / skipped=0、ATM IV 38.32%、delta 0.524、parity 交叉驗證 |TAIFEX−parity|=0.01%。
唯一 follow-up：§3C live-fetch wrapper（FinMind TaiFineOptionDaily 直接資料餵入；dataprobe 已驗證可行）。

---

## §3C follow-up：options_iv_surface_live（live-fetch wrapper，2026-12-18 完成）

User authorization（m20402）：「進行 live-fetch wrapper，完成後繼續下個 Phase，最後再回報執行成果」。

### 產物

- 新工具 `options_iv_surface_live`（`bawan/derivatives/options/tools.py`）：
  `async def options_iv_surface_live(trade_date, contract_month=None, rate=0.0175, futures_price=None) -> dict`。
- `bawan/derivatives/options/live_source.py`（options 域 I/O 邊界；計算仍委派 `OptionsService`）：
  - `build_live_surface`：抓 FinMind TXO 結算價 → 解標的價 F → 委派 `OptionsService.iv_surface`，加 `provenance` 塊。
  - `fetch_txo_settlements`：FinMind `TaiwanOptionDaily`（data_id=TXO），Bearer `FINMIND_API_TOKEN`（與 research 同源、本域不 import research）；結算價優先、close 備援。
  - `fetch_futures_settlement`：TAIFEX `futures_quotes`（同步、一般時段），結算價優先、收盤價備援；不可得回 None 降級。
  - `parity_fallback_f`：put-call parity 中位數 F＝median(K+(C−P)·e^{rT})（TXO 歐洲式、parity 成立）。
  - `resolve_contract_month`／`third_wednesday`：月選到期日＝第三個週三；當日到期向後滾。
- 標的價 F 解析順序（三級降級鏈）：顯式 `futures_price` → TAIFEX 結算價 → parity 中位數。
- 工具數 253→254、derivatives 20→21；README＋skills/bawan-mcp.md 更新（新增 `options_iv_surface_live` 條目）。

### Gates（§3C live wrapper）

- 全量 suite：**3319 passed** / 221 deselected / 1 xfailed（216s）。
- 針對性：registration **254 tools / 11 sources** ✓；`tests/derivatives/options/test_tools_live.py` **7 passed** ✓。
- lint-imports：**11 kept / 0 broken**；ruff check/format 新檔全 clean。
- verify_citations：**276/276 rate=1 badCount=0**——`bawan.macro.twei-merge.docs-merge` 引用更新至
  skills/bawan-mcp.md（1-2256、digest 736db2a9…）＋README.md（1-272、digest ec1d87d8…）新 digest，1/1 verified。

### Live probe（實際呼叫，trade_date=2026-12-16）

`options_iv_surface_live(trade_date="2026-12-16")` →

- contract_month **202701**、expiry **2027-01-20**（第三個週三）；F＝**36914.0**、source＝**taifex**（TAIFEX 解析成功、未降級 parity）。
- raw_rows 591、solved **590**、skipped 1（深 ITM put market_price 5570 超出可解 bracket，合法 skip）。
- summary：ATM call IV **38.32%**（K=36900）／ATM put IV 38.18%／mean IV 39.65%／oi_weighted IV 37.75%；strike 範圍 30600–54100。
- 與 §3C 純計算 probe（ATM IV 38.32%）一致——live-fetch 路徑與純計算路徑等價。

### 結論

§3C live-fetch wrapper 完整落地並驗證。Phase 3 三節（§3A 因子／§3C 選擇權 IV/Greeks／§3D 排程）＋§3C
follow-up 全數完成；§3b（盤中資料源）依裁決仍暫緩（解凍條件：升級 FinMind Sponsor）。

## §3C follow-up：contract token 週選支援（2026-12-19 完成）

需求：`options_iv_surface_live` 的 `contract_month` 原僅收月選（YYYYMM），支援週選/群組 token
（與 TAIFEX 工具命名一致：`202701W4`、`202701W`、`202701F`）。

### 產物（bawan/derivatives/options/）

- `live_source.py`：新增 `TOKEN_RE`（`(\d{6})(?:([FW])(\d+))?` 錨定全字比對）、`expiry_from_contract_token`
  （W→nth_weekday 週三、F→第三個週五、無字尾→月選）、`token_matcher`（回傳 per-row expiry predicate，
  月選只收無字尾列、W/F 只收同字尾列）；`resolve_contract_month` 改委派 token 解析；
  `fetch_txo_settlements`／`build_live_surface` 接受 token＋回傳 `expiry`；parity 改 per-row T 折現
  （`row_expiry or argument expiry`，跨系列各用自己到期日）；provenance 群組 token 時 `expiry=null`＋
  `expiries` 去重升序串列；TAIFEX F 借最近月選到期（`seen_months`）。
- `tools.py`：docstring＋schema 改完整 token 格式；錯誤訊息「contract token」；工具數 254 不變。
- `test_tools_live.py`：token 解析/拒絕/nth 越界/matcher 形狀＋parity 多系列＋fetch 過濾＋provenance 群組＋
  TAIFEX 借月選＋工具端 weekly passthrough／invalid token error（新增 8＋改造 4 測試）。
- 檔案：skills/bawan-mcp.md :1546-1553 條目改 token 格式＋expiries 說明；FEATURE-MAP §Q 補週選段。

### 實測（FinMind TXO，trade_date=2026-12-16）

- `202612W4` → 10 列全 W4 同到期 2026-12-23（第四個週三）；`202612W` → 5 到期日（12/23、12/30、1/6、1/13、1/20）；
  `202612F` → 0 列（TXO 無週選契約，合法空集）；月選 `202701` → 218 列 2027-01-20。
- 群組 token `202612W` 端到端：solved 22、ATM IV 28.66%（W4 近月 ATM call 37.94%＝月選 probe 同值，跨系列一致）。

### Gates

- 全量 suite：**3338 passed** / 221 deselected / 1 xfailed（213s）。
- 針對性：options 域 **112 passed**（含 test_tools_live 17）✓；registration 254 tools / 11 sources ✓。
- lint-imports：**11 kept / 0 broken**；ruff check 三檔全 clean、format 已格式化。
- verify_citations：**276/276 rate=1 badCount=0**——`bawan.macro.twei-merge.docs-merge` skills/bawan-mcp.md
  digest 重新整理（1-2256、sha256:c44746ac…，週選條目編輯）；README citation 未動仍 verified。

### 結論

contract token 週選支援完整落地：解析、列過濾、per-row 折現、provenance 全鏈路驗證，與月選路徑等價
（同到期日 ATM IV 一致）。