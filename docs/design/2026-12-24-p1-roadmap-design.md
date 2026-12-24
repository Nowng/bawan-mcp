# P1 路線設計：盤後分析四大功能（2026-12-24）

> 來源：`docs/review/2026-12-24-integrated-review.md` §4 P1 清單。
> 使用者已裁示：盤後日報做成 **MCP tool**（非 prompt 範本）；四項依序實作。
> 「文件/依賴修正」已由 commit b4467f5 完成，不在本設計範圍。

## 意圖與為什麼

> **Builder check 裁示（2026-12-24）**：獨立 reviewer 對初稿提出 9 題，全部由
> 設計者裁定併入本文（各節以「裁示」标注）。使用者裁示僅兩項：盤後日報做
> MCP tool、四項依序实作。

bawan-mcp 的資料面已達主流付費盤後軟體水準（三大法人、券資轉、大宗、重大訊息、
期權 IV/Greeks、選股、回測俱在），但缺「最后一公里」的编排层：一鍵盤後報告、
期權策略損益視覺化輸入、K 線型態標籤、選股結果直接進回測。本設計新增四支 MCP
工具補上這些缺口，全部长在现有模組之上，不引入新的重依賴。

## 目標／非目標

**目標**
1. 四支新工具，各自獨立可測、符合 repo 既有工具契約（`{"status": "error", ...}` dict、
   `ToolRegistrar` 註冊、read-only hint）。
2. 每支工具附 contract test＋unit test；`tests/macro/test_tools_registration.py` 的
   267 計數與 `skills/bawan-mcp.md` 索引同步更新。

**非目標**
- 不做 HTML/PDF 報告產出（日報回傳結構化 JSON，渲染交给 MCP client/LLM）。
- 不做即时提醒/排程推送（scheduler extra 已存在，但不在本期）。
- 不做期权历史数据库（payoff 用 live source＋用户提供权利金，不落地）。
- 不重構現有 screening/backtest 引擎。

## 全局約束（builder 必須遵守）

- **工具數計數**：每加一支工具，`tests/macro/test_tools_registration.py` 的斷言
  （現行 267）＋1，`skills/bawan-mcp.md` 對應節標題與索引表支數＋1。四支全加完後
  總數 271。
- **期權域純 numpy**：`bawan/derivatives/options/pricer.py` 明文「純 numpy、不引
  scipy」（roadmap §3c 裁決）。payoff 函式必須守住同一約束。
- **錯誤契約**：工具函式回傳 `{"status": "error", "error": str}` dict，不 raise
  （maverick tool contract）；注册採 `register_tools(registrar)` 模式。
  （裁示 9 附帶：现有同步 text 工具的 `@handle_api_errors` 会 raise
  `ToolError`，briefing 不得包它們，見項目 3。）
- **交易日感知**：涉及日期默认值时沿用 `TradingDate`/交易日曆慣例（參照
  `market_data_get_price_history` 的預設窗口逻辑）。
- **文件同步**：每項完成後更新 `skills/bawan-mcp.md`；repo 慣例為
  design→plan→ledger（`docs/design/`、`docs/plan/` 或 `docs/design/*-plan.md`）。

---

## 項目 1：期權 payoffs — `options_compute_payoffs`

**位置**：純函式加在 `bawan/derivatives/options/pricer.py`（或新
`payoff.py` 同目錄）；工具壳加在 `bawan/derivatives/options/tools.py`（沿用
`register()` 的 `fn.__name__` 注册模式）。

**簽名（草案）**
```python
async def options_compute_payoffs(
    legs: list[dict],          # {type: "call"|"put", side: "long"|"short",
                               #  strike: float, expiry: "YYYY-MM-DD",
                               #  premium: float(選填), quantity: int(預設1)}
    underlying_price: float,   # TXO 期貨价（裁示 6；非现指点位）
    price_grid: list[float] | None = None,  # 損益曲线取样点；預設以 strikes 展開±10%
) -> dict  # {"status":"success","points":[{price, pnl}...],"breakevens":[...],
           #  "max_profit": float|None,"max_loss": float|None,"legs_normalized":[...]}
```

**行為**
- 到期損益 = Σ leg 內在價值（call: max(S−K,0)；put: max(K−S,0)）× side × quantity
  − Σ premium × side × quantity。現金交割（TXO 特性），不做實體交割邏輯。
- **裁示 1（premium 語義）**：`premium` 省略時以 **0** 计（纯内在價值 payoff），
  回传 `premium_source: "intrinsic"`；有提供则用调用端值，标记
  `premium_source: "user"`。**不做理論权利金推算**——初稿的「IV=0 theoretical」
  与 pricer 的 vol>0 验证矛盾，廢弃；需要理論价的调用端自行先走
  `options_iv_surface`/`options_greeks`。工具保持纯函数。
- **裁示 6（基准与到期日）**：`underlying_price` = **TXO 期貨价**（Black-76
  语义，docstring 明示；传现指点位会有基差误差）。v1 **强制所有 legs 共用同一
  expiry**，不同则回 error（混合到期的「到期損益」无定义）。
- 最大值/最小值在 grid 上数值扫描；breakeven 为相邻符号变化线性插值。
- 验证：与已知组合（covered call、protective put、straddle、spread）的解析解对照。

**测试**：unit（纯函数、有限差分/解析解对照）＋ contract（注册名、错误契约）。

## 項目 2：K 線型態 — `technical_detect_patterns`

**位置**：新 `bawan/technical/patterns.py`（纯函数，输入 OHLCV DataFrame/records）；
工具壳加在 `bawan/technical/ta_tools.py`（`register()` 模式）。

**簽名（草案）**
```python
async def technical_detect_patterns(
    ticker: str,
    start_date: str, end_date: str | None = None,   # 預設 end−90 天窗口
    patterns: list[str] | None = None,   # 選填子集；預設全組
) -> dict  # {"status":"success","ticker","candles_scanned","detections":
           #  [{date, pattern, direction:"bullish"|"bearish", note}...]}
```

**第一批型態集（v1，纯 OHLC 規則、無外部依賴）**
- 單根：doji、hammer、hanging man、shooting star、marubozu
- 双根：engulfing（bullish/bearish）、harami（bullish/bearish）
- 三根：morning star、evening star、three white soldiers、three black crows
- 可选加 gap（開窗）標記。TA-Lib 已選裝時**不**改用 talib 函式（保持零依賴核心）。

- **裁示 3（价格 seam）**：用 `bawan/technical/price_adapter.py` 的
  `PriceHistoryAdapter`（同步 TWSE **還原權息 adjusted** bars，TechnicalService
  现有 seam）——技术分析惯例用复权价，避免除权息日人为 gap；**不用**
  market_data 的 DB-cached `PriceHistoryService` seam（wiring 不同）。初稿
  「同 `market_data_get_price_history` 的 engine seam」写法作废。

**行為**：逐根扫描标记；回传按日期排序。阈值参数（如 doji 实体占比）
集中在 `technical/config.py` 风格的 settings，给合理默认。

**测试**：unit（合成 K 線构造每个形态的 positive/negative case）＋ contract。

## 項目 3：盤後日報 — `post_market_briefing`

**裁示**：MCP tool（使用者已定）。

**裁示 2（编排层）**：直接呼叫 `bawan/sources/*` 取结构化数据，**不包现有同步
text 工具**（它们回传 formatted str 且 `@handle_api_errors` raise `ToolError`，
无法失败隔离/结构化）。「只組裝」修正为「輕量彙總」：前三強个股、涨跌停要点等
小型聚合逻辑在 briefing 模块内新写。

**裁示 9（registry）**：`register_all_tools` 对新 package fail-fast，需新增
`SOURCE_TAGS` 条目：briefing 声明 `twse/tpex/tdcc/mops`；`show_only_sources` 的
全有全无隐藏语义维持与现有工具一致（受限部署下工具整体消失，可接受）。

**裁示 5（超时可行性）**：同步 `requests` 源无法被 asyncio 取消——採
**best-effort**：每 section 经 thread pool（`asyncio.to_thread`）执行，超时则
放弃等待该节结果（线程继续跑完、持有 throttle lock 自然释放），docstring 明示。

**裁示 7（发布延迟）**：某节对该日尚无数据时回传该节
`{"status": "success", "data": null, "note": "not_yet_published"}`，**不算 error**；
默认日＝最近交易日，**不回退**较早日期（保持全域单一日契约）；前三强彙總
v1 仅覆盖**上市**（`otc_institutional_summary` 留待后续）。

**位置**：新模組 `bawan/briefing/`（`service.py` ＋ `tools.py`），编排版：只組裝、
不新演算法。注册进 platform registry（`register_all_tools`）。

**簽名（草案）**
```python
async def post_market_briefing(
    date: str | None = None,      # 預設＝最近一個已收盤交易日（交易日曆感知）
    focus: list[str] | None = None,  # 選填 sections 子集；預設全部
) -> dict
# sections:
#   market_overview   指数收盘/涨跌/成交（现有指数工具）
#   institutional     三大法人买卖超合计＋前三强个股（chips/institutional*）
#   credit            券资转变化（chips/margin_balance, short_sale_lending）
#   block_trades      大宗交易（chips/block_trades_*）
#   news              大盘重大讯息头条（market_data/mops/major_news）
#   movers            涨跌停/注意/处置股要点（现有风险标示工具）
```

**行為**
- 每 section 独立抓取、独立失败隔离：单节失败回传该节
  `{"status":"error","error":...}`，其余照常（顶层恒 `status:"success"`，
  参照 `market_data_get_price_history_batch` 的部分失败模式）。
- 平行抓取（asyncio gather）；单节有超时上限，避免拖垮整体。
- `focus` 只跑选中的 section。

**测试**：unit（mock 各 source service，验证组装/失败隔离/focus 过滤）＋ contract。

## 項目 4：選股→回測橋接 — `backtesting_from_screener`

**位置**：桥接函数放 `bawan/backtest/service_support.py` 同层新
`service_screener_bridge.py`（或 service.py 内新方法）；工具壳加在
`bawan/backtest/tools.py`。依赖注入沿用现有 service seam。

**簽名（草案）**
```python
async def backtesting_from_screener(
    screen: "bullish"|"bearish"|"custom",   # 对应现有 get_bullish/get_bearish/自订
    filters: dict | None = None,            # custom 时的筛选条件
    strategy: str = "sma_cross",             # 裁示 8：对齐现有默认
    strategy_params: dict | None = None,
    start_date: str, end_date: str | None = None,
    max_symbols: int = 20,                  #  universe 上限，防爆炸
) -> dict
# {"status":"success","universe":[...],"results":[每档 RunBacktest 摘要...],
#  "aggregate":{平均报酬、胜率、平均 sharpe...}}
```

**裁示 4（universe 新鲜度）**：读现有持久化 snapshot；若不存在或
`date_analyzed` 早于 `start_date`，仍执行但顶层回传 `warnings`（含 snapshot
日期），不自动重跑 screening。**custom 沿用现有 `get_by_criteria`（仅读
bullish snapshot、4 个 criteria 欄位）**，enum 维持 bullish/bearish/custom，
docstring 明示此限制。

**行為**
- 第一步：呼叫 `ScreeningService.get_bullish/get_bearish`（或 custom）取 universe。
- 第二步：对 universe 每档跑现有 `BacktestingService.run_backtest`；单档失败隔离。
- **裁示 8（策略参数）**：`strategy` 默认 `"sma_cross"`（对齐现有默认）；
  `strategy_params` 为 named-override kwargs dict（经 `merge_parameters` 合并）；
  **未知 key 回 error**（fail-fast，保 contract test 诚实）。
- 第三步：aggregate 汇总（平均/中位报酬、胜率）。`max_symbols` 截断并标记。
- universe 为空 → 顶层 success＋空结果＋提示（不是 error）。

**测试**：unit（mock screening＋backtest service，验证桥接/失败隔离/截断）＋
contract。

---

## 實作順序與依賴

1 → 2 → 3 → 4（每项独立可交付；3、4 依赖的现有服务已就绪，无相互依赖，
顺序按「小→大」排）。每项流程：design（本文件）→ plan → TDD 实作 → gate
（tests＋ruff＋import-linter）→ ledger 记录＋文件/计数同步。

## 留给 builder 的决定

- 各工具的精确参数命名/默认值细节（照本文件草案、对齐邻近工具惯例即可）。
- `post_market_briefing` 各 section 的超时数值。
- patterns v1 阈值默认值。
- 是否将四支工具各拆一个 plan 文件（repo 惯例倾向一 phase 一 plan）。

## Builder check 裁示清单（reviewer 9 題 → 設計者裁定）

| # | Reviewer 問題 | 裁定 |
|---|---|---|
| 1 | premium 省略时 IV=0 theoretical 与 pricer vol>0 验证矛盾 | premium 省略＝0（纯内在價值），标记 `intrinsic`；不做理论推算（見項目 1） |
| 2 | briefing 编排层：text 工具还是 source 函数？ | 直接呼 `bawan/sources/*`；前三强/涨跌停聚合为 lightweight 新写（見項目 3） |
| 3 | 价格 seam：adjusted 还是 raw？哪个 seam？ | `PriceHistoryAdapter`（還原權息 adjusted），technical 现有 seam（見項目 2） |
| 4 | universe 新鲜度与 custom 语义 | 读现有 snapshot＋staleness warning；custom＝现有 `get_by_criteria`（bullish-only）（見項目 4） |
| 5 | 同步源无法 asyncio 取消 | best-effort：thread pool＋放弃等待（見項目 3） |
| 6 | futures vs spot、混合到期 | TXO 期貨价；v1 强制单一 expiry（見項目 1） |
| 7 | 发布延迟、无数据 vs error | 未发布节＝success+`not_yet_published`；不回退日期；前三强仅上市（見項目 3） |
| 8 | strategy 默认值与未知 key 策略 | 默认 `"sma_cross"`；未知 key 回 error（見項目 4） |
| 9 | registry SOURCE_TAGS 与 hide 语义 | 新增条目 `twse/tpex/tdcc/mops`；全有全无隐藏维持一致（見全局約束） |