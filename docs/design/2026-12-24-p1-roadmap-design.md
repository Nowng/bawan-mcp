# P1 路線設計：盤後分析四大功能（2026-12-24）

> 來源：`docs/review/2026-12-24-integrated-review.md` §4 P1 清單。
> 使用者已裁示：盤後日報做成 **MCP tool**（非 prompt 範本）；四項依序實作。
> 「檔案/依賴修正」已由 commit b4467f5 完成，不在本設計範圍。

## 意圖與為什麼

> **Builder check 裁示（2026-12-24）**：獨立 reviewer 對初稿提出 9 題，全部由
> 設計者裁定併入本文（各節以「裁示」標註）。使用者裁示僅兩項：盤後日報做
> MCP tool、四項依序實作。

bawan-mcp 的資料面已達主流付費盤後軟體水準（三大法人、券資轉、大宗、重大訊息、
期權 IV/Greeks、選股、回測俱在），但缺「最後一公里」的編排層：一鍵盤後報告、
期權策略損益視覺化輸入、K 線型態標籤、選股結果直接進回測。本設計新增四支 MCP
工具補上這些缺口，全部長在現有模組之上，不引入新的重依賴。

## 目標／非目標

**目標**
1. 四支新工具，各自獨立可測、符合 repo 既有工具契約（`{"status": "error", ...}` dict、
   `ToolRegistrar` 註冊、read-only hint）。
2. 每支工具附 contract test＋unit test；`tests/macro/test_tools_registration.py` 的
   267 計數與 `skills/bawan-mcp.md` 索引同步更新。

**非目標**
- 不做 HTML/PDF 報告產出（日報回傳結構化 JSON，渲染交給 MCP client/LLM）。
- 不做即時提醒/排程推送（scheduler extra 已存在，但不在本期）。
- 不做期權歷史資料庫（payoff 用 live source＋使用者提供權利金，不落地）。
- 不重構現有 screening/backtest 引擎。

## 全域性約束（builder 必須遵守）

- **工具數計數**：每加一支工具，`tests/macro/test_tools_registration.py` 的斷言
  （現行 267）＋1，`skills/bawan-mcp.md` 對應節標題與索引表支數＋1。四支全加完後
  總數 271。
- **期權域純 numpy**：`bawan/derivatives/options/pricer.py` 明文「純 numpy、不引
  scipy」（roadmap §3c 裁決）。payoff 函式必須守住同一約束。
- **錯誤契約**：工具函式回傳 `{"status": "error", "error": str}` dict，不 raise
  （maverick tool contract）；註冊採 `register_tools(registrar)` 模式。
  （裁示 9 附帶：現有同步 text 工具的 `@handle_api_errors` 會 raise
  `ToolError`，briefing 不得包它們，見專案 3。）
- **交易日感知**：涉及日期預設值時沿用 `TradingDate`/交易日曆慣例（參照
  `market_data_get_price_history` 的預設視窗邏輯）。
- **檔案同步**：每項完成後更新 `skills/bawan-mcp.md`；repo 慣例為
  design→plan→ledger（`docs/design/`、`docs/plan/` 或 `docs/design/*-plan.md`）。

---

## 專案 1：期權 payoffs — `options_compute_payoffs`

**位置**：純函式加在 `bawan/derivatives/options/pricer.py`（或新
`payoff.py` 同目錄）；工具殼加在 `bawan/derivatives/options/tools.py`（沿用
`register()` 的 `fn.__name__` 註冊模式）。

**簽名（草案）**
```python
async def options_compute_payoffs(
    legs: list[dict],          # {type: "call"|"put", side: "long"|"short",
                               #  strike: float, expiry: "YYYY-MM-DD",
                               #  premium: float(選填), quantity: int(預設1)}
    underlying_price: float,   # TXO 期貨價（裁示 6；非現指點位）
    price_grid: list[float] | None = None,  # 損益曲線取樣點；預設以 strikes 展開±10%
) -> dict  # {"status":"success","points":[{price, pnl}...],"breakevens":[...],
           #  "max_profit": float|None,"max_loss": float|None,"legs_normalized":[...]}
```

**行為**
- 到期損益 = Σ leg 內在價值（call: max(S−K,0)；put: max(K−S,0)）× side × quantity
  − Σ premium × side × quantity。現金交割（TXO 特性），不做實體交割邏輯。
- **裁示 1（premium 語義）**：`premium` 省略時以 **0** 計（純內在價值 payoff），
  回傳 `premium_source: "intrinsic"`；有提供則用呼叫端值，標記
  `premium_source: "user"`。**不做理論權利金推算**——初稿的「IV=0 theoretical」
  與 pricer 的 vol>0 驗證矛盾，廢棄；需要理論價的呼叫端自行先走
  `options_iv_surface`/`options_greeks`。工具保持純函式。
- **裁示 6（基準與到期日）**：`underlying_price` = **TXO 期貨價**（Black-76
  語義，docstring 明示；傳現指點位會有基差誤差）。v1 **強制所有 legs 共用同一
  expiry**，不同則回 error（混合到期的「到期損益」無定義）。
- 最大值/最小值在 grid 上數值掃描；breakeven 為相鄰符號變化線性插值。
- 驗證：與已知組合（covered call、protective put、straddle、spread）的解析解對照。

**測試**：unit（純函式、有限差分/解析解對照）＋ contract（註冊名、錯誤契約）。

## 專案 2：K 線型態 — `technical_detect_patterns`

**位置**：新 `bawan/technical/patterns.py`（純函式，輸入 OHLCV DataFrame/records）；
工具殼加在 `bawan/technical/ta_tools.py`（`register()` 模式）。

**簽名（草案）**
```python
async def technical_detect_patterns(
    ticker: str,
    start_date: str, end_date: str | None = None,   # 預設 end−90 天視窗
    patterns: list[str] | None = None,   # 選填子集；預設全組
) -> dict  # {"status":"success","ticker","candles_scanned","detections":
           #  [{date, pattern, direction:"bullish"|"bearish", note}...]}
```

**第一批型態集（v1，純 OHLC 規則、無外部依賴）**
- 單根：doji、hammer、hanging man、shooting star、marubozu
- 雙根：engulfing（bullish/bearish）、harami（bullish/bearish）
- 三根：morning star、evening star、three white soldiers、three black crows
- 可選加 gap（開窗）標記。TA-Lib 已選裝時**不**改用 talib 函式（保持零依賴核心）。

- **裁示 3（價格 seam）**：用 `bawan/technical/price_adapter.py` 的
  `PriceHistoryAdapter`（同步 TWSE **還原權息 adjusted** bars，TechnicalService
  現有 seam）——技術分析慣例用復權價，避免除權息日人為 gap；**不用**
  market_data 的 DB-cached `PriceHistoryService` seam（wiring 不同）。初稿
  「同 `market_data_get_price_history` 的 engine seam」寫法作廢。

**行為**：逐根掃描標記；回傳按日期排序。閾值引數（如 doji 實體佔比）
集中在 `technical/config.py` 風格的 settings，給合理預設。

**測試**：unit（合成 K 線構造每個形態的 positive/negative case）＋ contract。

## 專案 3：盤後日報 — `post_market_briefing`

**裁示**：MCP tool（使用者已定）。

**裁示 2（編排層）**：直接呼叫 `bawan/sources/*` 取結構化資料，**不包現有同步
text 工具**（它們回傳 formatted str 且 `@handle_api_errors` raise `ToolError`，
無法失敗隔離/結構化）。「只組裝」修正為「輕量彙總」：前三強個股、漲跌停要點等
小型聚合邏輯在 briefing 模組內新寫。

**裁示 9（registry）**：`register_all_tools` 對新 package fail-fast，需新增
`SOURCE_TAGS` 條目：briefing 宣告 `twse/tpex/tdcc/mops`；`show_only_sources` 的
全有全無隱藏語義維持與現有工具一致（受限部署下工具整體消失，可接受）。

**裁示 5（超時可行性）**：同步 `requests` 源無法被 asyncio 取消——採
**best-effort**：每 section 經 thread pool（`asyncio.to_thread`）執行，超時則
放棄等待該節結果（執行緒繼續跑完、持有 throttle lock 自然釋放），docstring 明示。

**裁示 7（釋出延遲）**：某節對該日尚無資料時回傳該節
`{"status": "success", "data": null, "note": "not_yet_published"}`，**不算 error**；
預設日＝最近交易日，**不回退**較早日期（保持全域單一日契約）；前三強彙總
v1 僅覆蓋**上市**（`otc_institutional_summary` 留待後續）。

**位置**：新模組 `bawan/briefing/`（`service.py` ＋ `tools.py`），編排版：只組裝、
不新演演算法。註冊進 platform registry（`register_all_tools`）。

**簽名（草案）**
```python
async def post_market_briefing(
    date: str | None = None,      # 預設＝最近一個已收盤交易日（交易日曆感知）
    focus: list[str] | None = None,  # 選填 sections 子集；預設全部
) -> dict
# sections:
#   market_overview   指數收盤/漲跌/成交（現有指數工具）
#   institutional     三大法人買賣超合計＋前三強個股（chips/institutional*）
#   credit            券資轉變化（chips/margin_balance, short_sale_lending）
#   block_trades      大宗交易（chips/block_trades_*）
#   news              大盤重大訊息頭條（market_data/mops/major_news）
#   movers            漲跌停/注意/處置股要點（現有風險標示工具）
```

**行為**
- 每 section 獨立抓取、獨立失敗隔離：單節失敗回傳該節
  `{"status":"error","error":...}`，其餘照常（頂層恆 `status:"success"`，
  參照 `market_data_get_price_history_batch` 的部分失敗模式）。
- 平行抓取（asyncio gather）；單節有超時上限，避免拖垮整體。
- `focus` 只跑選中的 section。

**測試**：unit（mock 各 source service，驗證組裝/失敗隔離/focus 過濾）＋ contract。

## 專案 4：選股→回測橋接 — `backtesting_from_screener`

**位置**：橋接函式放 `bawan/backtest/service_support.py` 同層新
`service_screener_bridge.py`（或 service.py 內新方法）；工具殼加在
`bawan/backtest/tools.py`。依賴注入沿用現有 service seam。

**簽名（草案）**
```python
async def backtesting_from_screener(
    screen: "bullish"|"bearish"|"custom",   # 對應現有 get_bullish/get_bearish/自訂
    filters: dict | None = None,            # custom 時的篩選條件
    strategy: str = "sma_cross",             # 裁示 8：對齊現有預設
    strategy_params: dict | None = None,
    start_date: str, end_date: str | None = None,
    max_symbols: int = 20,                  #  universe 上限，防爆炸
) -> dict
# {"status":"success","universe":[...],"results":[每檔 RunBacktest 摘要...],
#  "aggregate":{平均報酬、勝率、平均 sharpe...}}
```

**裁示 4（universe 新鮮度）**：讀現有持久化 snapshot；若不存在或
`date_analyzed` 早於 `start_date`，仍執行但頂層回傳 `warnings`（含 snapshot
日期），不自動重跑 screening。**custom 沿用現有 `get_by_criteria`（僅讀
bullish snapshot、4 個 criteria 欄位）**，enum 維持 bullish/bearish/custom，
docstring 明示此限制。

**行為**
- 第一步：呼叫 `ScreeningService.get_bullish/get_bearish`（或 custom）取 universe。
- 第二步：對 universe 每檔跑現有 `BacktestingService.run_backtest`；單檔失敗隔離。
- **裁示 8（策略引數）**：`strategy` 預設 `"sma_cross"`（對齊現有預設）；
  `strategy_params` 為 named-override kwargs dict（經 `merge_parameters` 合併）；
  **未知 key 回 error**（fail-fast，保 contract test 誠實）。
- 第三步：aggregate 彙總（平均/中位報酬、勝率）。`max_symbols` 截斷並標記。
- universe 為空 → 頂層 success＋空結果＋提示（不是 error）。

**測試**：unit（mock screening＋backtest service，驗證橋接/失敗隔離/截斷）＋
contract。

---

## 實作順序與依賴

1 → 2 → 3 → 4（每項獨立可交付；3、4 依賴的現有服務已就緒，無相互依賴，
順序按「小→大」排）。每項流程：design（本檔案）→ plan → TDD 實作 → gate
（tests＋ruff＋import-linter）→ ledger 記錄＋檔案/計數同步。

## 留給 builder 的決定

- 各工具的精確引數命名/預設值細節（照本檔案草案、對齊鄰近工具慣例即可）。
- `post_market_briefing` 各 section 的超時數值。
- patterns v1 閾值預設值。
- 是否將四支工具各拆一個 plan 檔案（repo 慣例傾向一 phase 一 plan）。

## Builder check 裁示清單（reviewer 9 題 → 設計者裁定）

| # | Reviewer 問題 | 裁定 |
|---|---|---|
| 1 | premium 省略時 IV=0 theoretical 與 pricer vol>0 驗證矛盾 | premium 省略＝0（純內在價值），標記 `intrinsic`；不做理論推算（見專案 1） |
| 2 | briefing 編排層：text 工具還是 source 函式？ | 直接呼 `bawan/sources/*`；前三強/漲跌停聚合為 lightweight 新寫（見專案 3） |
| 3 | 價格 seam：adjusted 還是 raw？哪個 seam？ | `PriceHistoryAdapter`（還原權息 adjusted），technical 現有 seam（見專案 2） |
| 4 | universe 新鮮度與 custom 語義 | 讀現有 snapshot＋staleness warning；custom＝現有 `get_by_criteria`（bullish-only）（見專案 4） |
| 5 | 同步源無法 asyncio 取消 | best-effort：thread pool＋放棄等待（見專案 3） |
| 6 | futures vs spot、混合到期 | TXO 期貨價；v1 強制單一 expiry（見專案 1） |
| 7 | 釋出延遲、無資料 vs error | 未釋出節＝success+`not_yet_published`；不回退日期；前三強僅上市（見專案 3） |
| 8 | strategy 預設值與未知 key 策略 | 預設 `"sma_cross"`；未知 key 回 error（見專案 4） |
| 9 | registry SOURCE_TAGS 與 hide 語義 | 新增條目 `twse/tpex/tdcc/mops`；全有全無隱藏維持一致（見全域性約束） |