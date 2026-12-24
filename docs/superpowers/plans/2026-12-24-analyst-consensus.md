# 法人共識資料（Yahoo analyst consensus）實施計劃

日期：2026-12-24
狀態：待使用者 review

**For agentic workers:** 每個 task 獨立完成、獨立 commit；步驟是checkbox逐項執行；測試先行
（先寫失敗測試→跑確認失敗→實作→跑確認透過→commit）。遇到與本計劃不符的實況，停下來回報，
不要自行變更設計。

## Goal

新增 `get_analyst_consensus(symbol)` MCP 工具（Yahoo Finance quoteSummary v10：法人共識
EPS 預估、目標價、評等、覆蓋人數），附 watchlist 覆蓋盤點指令碼 `python -m bawan.analyst.audit`。

## Architecture

- `bawan/sources/yahoo_analyst/`：Yahoo 專用客戶端（cookie+crumb 握手、quoteSummary 抓取、
  純函式 parse、字尾解析 .TW→.TWO fallback）。重用 `TWSEAPIClient.fetch_bytes()` 獲得
  throttle/breaker/cache/single-flight（throttle_key → yahoo.com 獨立節流桶）。
- `bawan/analyst/`：新 tool-domain 套件（`register_tools(registrar, client)` 模式）＋
  `audit.py` 覆蓋盤點指令碼。
- `bawan/platform/registry.py`：`SOURCES` 加 `yahoo`、`SOURCE_TAGS` 加 `bawan.analyst → {yahoo}`。

## Tech Stack

Python 3.12、FastMCP（ToolRegistrar 模式）、requests（經 TWSEAPIClient）、SQLAlchemy
（僅 audit 指令碼讀 watchlist 表）、pytest（markers: offline/integration）、ruff（line-length 100）。

## Spec

- 設計檔案：`docs/superpowers/specs/2026-12-24-analyst-consensus-design.md`（D1–D7 決策與理由）
- wagui spec store：`.wagui/stores/bawan/` nodes `bawan.analyst.consensus`、
  `bawan.analyst.coverage-audit`、`bawan.analyst.source-tag`
- 實測 fixture：`tests/fixtures/yahoo_analyst/quoteSummary_2330_tw.json`、
  `tests/fixtures/yahoo_analyst/quoteSummary_3529_two.json`（2026-12-24 真實 API 響應）

## Global Constraints

- 金額/分數一律 `Decimal(str(raw))`（raw 為 float；禁止 float 算術）。
- 使用者面向文字一律繁體中文；工具輸出尾行必須標註「Yahoo Finance 第三方彙總（非交易所官方）」＋快照時間。
- 不新增第三方依賴（requests 已經由 TWSEAPIClient 引入）。
- 型態類別一律 `@dataclass(frozen=True)`（repo 慣例）。
- 工具註冊必須經 `ToolRegistrar`（`register_tools(registrar, client=None)` 籤名），
  不直接裸用 FastMCP（否則丟 output_schema=None/READ_ONLY/tags 預設值）。
- pytest 預設 `-m "not integration"`；真實 API 測試必須標 `@pytest.mark.integration`。
- 除 `registry.py`（SOURCES/SOURCE_TAGS 兩行）與 `tests/macro/test_tools_registration.py`
  （工具總數斷言）外，不修改其他網域程式碼。
- ruff：line-length 100、select E/W/F/I/B/C4/UP；commit 前 `ruff check` 須乾淨。
- commit message 風格跟隨 `git log --oneline -10` 現有慣例。

## Review Focus（reviewer 特別注意）

1. cookie/crumb 握手的執行緒安全：`YahooAnalystClient` 自有 handshake 快取須 `threading.Lock`
   保護（TWSEAPIClient 本身 thread-safe，但握手狀態是我們自己的）。
2. 404 偵測：`fetch_bytes` 只回 bytes 不回 status code → 必須靠 body JSON
   `quoteSummary.error.code == "Not Found"` 判斷「Yahoo 無此代號」；非 JSON body（HTML 封鎖頁）
   是另一種錯誤，不可混為 404。
3. `show_only_sources` 語義：yahoo 是獨立 tag（`bawan.analyst` 套件），關閉 twse/tpex
   不得影響 `get_analyst_consensus` 可見性。
4. 全域工具總數斷言 264→265（`tests/macro/test_tools_registration.py`）。
5. Decimal 轉換必須 `Decimal(str(raw))`，不可 `Decimal(raw)`。
6. `audit.py` 跨網域 import（`bawan.portfolio.watchlist`）須附註釋說明理由
   （import-linter 無契約禁止；先例 research→technical 有 P3c R6 註解除外說明）。
7. **代號轉換正確性（使用者 m00330 特別指示）**：`resolve_symbol` 嚴禁 stripping 英數字——
   `00713B` 只產生 `00713B.TW`/`00713B.TWO` 候選（實測 `00713.TW` 是另一檔 ETF，
   去字母會拿到錯資料）；watchlist 的 String(10) 可存英數代號，audit 路徑同樣適用此規則。

---

## Task 1: Yahoo analyst 客戶端（bawan/sources/yahoo_analyst/）

**Files:**
- Create: `bawan/sources/yahoo_analyst/__init__.py`、`bawan/sources/yahoo_analyst/client.py`
- Create: `tests/analyst/test_client.py`、`tests/analyst/test_live.py`
- 使用既有 fixture：`tests/fixtures/yahoo_analyst/quoteSummary_2330_tw.json`、
  `tests/fixtures/yahoo_analyst/quoteSummary_3529_two.json`

**Interfaces:**
- Consumes: `bawan.platform.api_client.TWSEAPIClient`（`get_instance()`、
  `fetch_bytes(url, params=None, headers=None, timeout=30.0, cache_ttl=0) -> bytes`）；
  `bawan.platform.exceptions` 的 `InvalidArgument`（若存在則用，否則 `ValueError`——以
  `grep -rn "class InvalidArgument" bawan/` 確認）。
- Produces:
  ```python
  # bawan/sources/yahoo_analyst/client.py
  @dataclass(frozen=True)
  class EpsEstimate:
      period: str                    # "0q" | "+1q" | "0y" | "+1y"
      avg: Decimal | None
      high: Decimal | None
      low: Decimal | None
      number_of_analysts: int | None
      year_ago_eps: Decimal | None

  @dataclass(frozen=True)
  class RatingDistribution:
      strong_buy: int
      buy: int
      hold: int
      sell: int
      strong_sell: int

  @dataclass(frozen=True)
  class AnalystConsensus:
      symbol: str                    # 解析後完整符號，如 "2330.TW"
      currency: str                  # financialCurrency，如 "TWD"
      current_price: Decimal | None
      target_mean: Decimal | None
      target_median: Decimal | None
      target_high: Decimal | None
      target_low: Decimal | None
      recommendation_key: str | None       # "strong_buy" ...
      recommendation_mean: Decimal | None  # 1(強買)–5(賣出)
      analyst_count: int | None
      distribution: RatingDistribution | None
      eps_estimates: tuple[EpsEstimate, ...]  # 順序 0q, +1q, 0y, +1y

  def parse_consensus(payload: dict, symbol: str) -> AnalystConsensus: ...
  def resolve_symbol(symbol: str) -> tuple[str, ...]: ...
      # "2330" → ("2330.TW", "2330.TWO")；"2330.TW" → ("2330.TW",)；
      # "00713B" → ("00713B.TW", "00713B.TWO")——英數代號照字加字尾，
      # 嚴禁去字母（實測 00713.TW 是另一檔 ETF＝元大高股息低波動，
      # ≠ 00713B 債券 ETF；去字母會拿到錯標的資料，見設計 D3）。
      # 輸入先 strip().upper()；已含 .TW/.TWO 字尾照字用；其他字尾原樣單元素回傳。

  class YahooAnalystClient:
      def __init__(self, api_client: TWSEAPIClient | None = None) -> None: ...
      def get_consensus(self, symbol: str) -> AnalystConsensus | None: ...
      # None = Yahoo 查無此代號（所有候選都 404）；200 但欄位 null = 命中但稀疏（由上層判斷）。
      # 其他上遊錯誤（非 JSON、網路失敗）直接丟擲（經 TWSEAPIClient/requests 異常）。
  ```
- `bawan/sources/yahoo_analyst/__init__.py` 匯出：`AnalystConsensus, EpsEstimate,
  RatingDistribution, YahooAnalystClient`。

**Steps:**

- [ ] 1. `mkdir -p tests/analyst`；寫 `tests/analyst/test_client.py` 失敗測試：
  - `test_parse_2330`：載 fixture `quoteSummary_2330_tw.json` → `parse_consensus(payload, "2330.TW")`，
    斷言：`analyst_count == 35`、`recommendation_key == "strong_buy"`、
    `recommendation_mean == Decimal("1.30556")`、`target_mean == Decimal("3422.7144")`、
    `target_median == Decimal("3358.0")`、`target_high == Decimal("5000.0")`、
    `target_low == Decimal("2700.0")`、`current_price == Decimal("2120.0")`、
    `currency == "TWD"`、distribution 0m 期 `strong_buy=9, buy=26, hold=1, sell=0, strong_sell=0`、
    eps 0q `avg == Decimal("33.14312")`、`number_of_analysts == 21`。
    （以 fixture 實際值為準，先 `python3 -c "import json; ..."` 核對再寫斷言。）
  - `test_parse_3529_two`：fixture `quoteSummary_3529_two.json` → `analyst_count == 7`、
    `target_mean == Decimal("3792.8572")`、eps 四期 avg 分別
    `9.56684 / 10.74823 / 33.67637 / 45.41534`（同樣先核對 fixture）。
  - `test_resolve_symbol`：`"2330"→("2330.TW","2330.TWO")`、`" 3529 "→("3529.TW","3529.TWO")`、
    `"2330.tw"→("2330.TW",)`、`"3529.TWO"→("3529.TWO",)`、
    `"00713B"→("00713B.TW","00713B.TWO")`（斷言候選永不包含 `"00713.TW"`——
    去字母即錯標的，設計 D3 實測證據）。
- [ ] 2. 跑 `pytest tests/analyst/test_client.py -x` 確認失敗（ImportError）。
- [ ] 3. 實作 `bawan/sources/yahoo_analyst/client.py`：dataclasses、`parse_consensus`
  （raw/fmt dict 取 `raw` → `Decimal(str(raw))`；缺失/null → None；eps 期序固定
  `0q, +1q, 0y, +1y`）、`resolve_symbol`。
- [ ] 4. 跑 `pytest tests/analyst/test_client.py -x` 確認 parse/resolve 測試透過。
- [ ] 5. 寫握手/fetch 失敗測試（monkeypatch `TWSEAPIClient.fetch_bytes` 回假 bytes）：
  - 成功路徑：handshake（GET `https://fc.yahoo.com/` 取 cookie → GET getcrumb 取 crumb）後
    GET quoteSummary（URL 含 `modules=financialData,earningsTrend,recommendationTrend&crumb=`）
    → 回 `AnalystConsensus`。
  - fallback：`.TW` 請求回 `{"quoteSummary":{"error":{"code":"Not Found","httpStatus":404}}}`、
    `.TWO` 回正常 payload → `get_consensus("3529")` 回 `.TWO` 的共識。
  - 全 404：兩候選都回 Not Found → `get_consensus("9999")` 回 `None`。
  - 非 JSON body（如 `b"<html>blocked</html>"`）→ 丟擲（非靜默 None）。
  - 握手快取：連續兩次 `get_consensus` 只握手一次（fetch_bytes 呼叫次數斷言）。
- [ ] 6. 跑測試確認失敗，實作 `YahooAnalystClient`：
  - 專屬 `requests.Session`（cookie jar）＋`threading.Lock` 保護 `_ensure_handshake()`；
    crumb 失效/非 JSON 回應時重握手一次再拋。
  - quoteSummary 走 `self._api.fetch_bytes(url, params=..., headers={"Cookie": <session cookie 序列>,
    "User-Agent": <瀏覽器 UA>}, cache_ttl=86400)`；握手請求 `cache_ttl=0`。
  - 404 判斷：body JSON `quoteSummary.error.code == "Not Found"` → 下一候選。
  - 解析結果 in-process dict 網存（裸代號→完整符號），不加 TTL。
- [ ] 7. 寫 `tests/analyst/test_live.py`：`@pytest.mark.integration` 真實 smoke——
  `get_consensus("2330")` 非 None 且 `analyst_count` 為正整數（不硬斷言數值）。
- [ ] 8. `pytest tests/analyst/ -x`（非 integration）全綠；`ruff check bawan/sources/yahoo_analyst tests/analyst`。
- [ ] 9. Commit：`feat(sources): Yahoo analyst consensus 客戶端（quoteSummary v10＋字尾解析）`。

## Task 2: MCP 工具 get_analyst_consensus（bawan/analyst/）

**Files:**
- Create: `bawan/analyst/__init__.py`、`bawan/analyst/tools.py`
- Create: `tests/analyst/test_tools.py`
- Modify: `bawan/platform/registry.py`（SOURCES ＋ `SOURCES["yahoo"] = "Yahoo 奇摩股市（Yahoo Finance）"`；
  SOURCE_TAGS ＋ `SOURCE_TAGS["bawan.analyst"] = frozenset({"yahoo"})`）
- Modify: `tests/macro/test_tools_registration.py`（:58 工具總數 264 → 265）

**Interfaces:**
- Consumes: Task 1 的 `YahooAnalystClient.get_consensus(symbol) -> AnalystConsensus | None`；
  `bawan.platform.decorators.handle_api_errors`；`bawan.platform.registry.ToolRegistrar`。
- Produces:
  ```python
  # bawan/analyst/tools.py
  def format_consensus(consensus: AnalystConsensus) -> str: ...
      # 中文格式化（純函式，可測）：覆蓋人數、評等（key 對映中文＋recommendationMean/5）、
      # 評等分佈（近月）、目標價 mean/median/high/low、現價與隱含空間、分期 EPS 預估
      # （0q/+1q/0y/+1y 的 avg 與家數、yearAgoEps 成長）、尾行來源標註＋快照時間。
  def register_tools(registrar: "ToolRegistrar", client=None) -> None:
      # 內部 @registrar.tool + @handle_api_errors() 註冊 get_analyst_consensus(symbol: str) -> str
  # bawan/analyst/__init__.py
  def register_tools(registrar: "ToolRegistrar", client=None) -> None: ...  # 轉發 tools
  ```

**Steps:**

- [ ] 1. 寫 `tests/analyst/test_tools.py` 失敗測試（FakeMCP/ToolRegistrar 模式，參照
  `tests/contract/` 現有寫法——先讀一個現有 contract test 照搬骨架）：
  - 工具 `get_analyst_consensus` 有註冊；tags == `{"yahoo"}`。
  - `format_consensus`（用 fixture parse 出的共識）：輸出含「Yahoo Finance」「第三方彙總」、
    目標價數字、EPS 數字、快照時間；不含原始英文 key（如 `strong_buy` 未對映）。
  - miss 路徑：fake client 回 None → 工具拋 `InvalidArgument`（或 `handle_api_errors`
    轉 ToolError）且中文訊息含「Yahoo 查無此代號」。
- [ ] 2. 跑測試確認失敗。
- [ ] 3. 實作 `bawan/analyst/tools.py` ＋ `__init__.py`；改 `registry.py` 兩行；
  改 macro 總數斷言 265。
- [ ] 4. `pytest tests/analyst/test_tools.py tests/macro/ -x` 全綠。
- [ ] 5. 檢查 `README.md`（及 `docs/` 內工具清單）是否有工具列表——有則補 `get_analyst_consensus`
  條目與 yahoo 來源說明；沒有則跳過。
- [ ] 6. `ruff check bawan/analyst tests/analyst bawan/platform/registry.py`；
  `pytest tests/macro -x`。
- [ ] 7. Commit：`feat(analyst): get_analyst_consensus 工具＋yahoo source tag`。

## Task 3: watchlist 覆蓋盤點指令碼（bawan/analyst/audit.py）

**Files:**
- Create: `bawan/analyst/audit.py`
- Create: `tests/analyst/test_audit.py`

**Interfaces:**
- Consumes: Task 1 的 `YahooAnalystClient.get_consensus`；
  `bawan.portfolio.watchlist.WATCHLISTS / WATCHLIST_ITEMS`（跨網域 import，加註釋：
  「僅讀表定義；import-linter 無契約禁止 analyst→portfolio 資料層；先例 P3c R6」）；
  `bawan.platform.db.read_only_session_scope / create_engine_from_settings`；
  `bawan.platform.config` settings（engine 組法對齊 `bawan/screening/__init__.py:24-30`）。
- Produces:
  ```python
  # bawan/analyst/audit.py
  @dataclass(frozen=True)
  class AuditRow:
      symbol: str                    # 輸入代號
      resolved: str | None           # 解析後符號（miss 時 None）
      status: str                    # "hit" | "thin" | "miss"
      analyst_count: int | None
      eps_0y: Decimal | None
      eps_plus_1y: Decimal | None
      target_mean: Decimal | None
      recommendation_key: str | None
      note: str                      # miss/thin 原因說明

  def audit_symbols(symbols: Sequence[str], fetcher: Callable[[str], AnalystConsensus | None],
                    *, thin_threshold: int = 3) -> list[AuditRow]: ...
  def collect_watchlist_symbols(engine: Engine, watchlist_name: str) -> list[str]: ...
      # 表不存在 → 拋 ValueError（中文：watchlist 尚未建立）
  def format_audit_report(rows: list[AuditRow]) -> str: ...  # 表格＋末尾 hit/thin/miss 統計與覆蓋率

  # __main__: argparse --watchlist NAME（預設讀全部 watchlist 匯總）或位置引數 symbols...
  # python -m bawan.analyst.audit --watchlist <name>
  ```

**Steps:**

- [ ] 1. 寫 `tests/analyst/test_audit.py` 失敗測試（fake fetcher，不打真實 API）：
  - hit（35 人）/thin（2 人 < 3）/miss（None）分類正確；`thin_threshold` 可注入。
  - miss 時 `resolved is None`、note 含「查無」。
  - `format_audit_report` 含統計摘要（hit/thin/miss 家數、覆蓋率百分比）。
  - `collect_watchlist_symbols`：in-memory sqlite ＋ `ensure_schema(METADATA)` ＋ 插入
    watchlist/items → 取回 symbols 字母序去重；空 watchlist → ValueError 中文。
- [ ] 2. 跑測試確認失敗。
- [ ] 3. 實作 `audit.py`（純函式＋`__main__` DB 讀取；DB 讀取部分以 `collect_watchlist_symbols`
  保持可測）。
- [ ] 4. `pytest tests/analyst/test_audit.py -x` 全綠。
- [ ] 5. 真實煙測（可選、需網路）：`python -m bawan.analyst.audit 2330 3529 9999`
  確認輸出 hit/thin/miss 合理（若本機 bawan.db 無 watchlist 表則只用命令列模式）。
- [ ] 6. `ruff check bawan/analyst tests/analyst`。
- [ ] 7. Commit：`feat(analyst): watchlist 法人共識覆蓋盤點指令碼`。

## Task 4: 全量回歸＋integration smoke＋wagui 收尾

**Files:**
- Modify: 無預期（若回歸失敗才修）

**Steps:**

- [ ] 1. `pytest -x -q`（非 integration 全量；預期含 macro 265 斷言全綠）。
- [ ] 2. `pytest tests/analyst/test_live.py -m integration -v`（真實 Yahoo API smoke；
  若網路封鎖則記錄並跳過，不阻塞）。
- [ ] 3. `ruff check .`；`lint-imports`（13 契約全過）。
- [ ] 4. wagui 收尾（.wagui/stores/bawan）：
  - `wg_scan` 更新 facts；
  - 新增 impl-note node（type: impl-note）記錄實作位置：
    `bawan/sources/yahoo_analyst/client.py`、`bawan/analyst/{__init__,tools,audit}.py`、
    `registry.py` 變更，edges 連回三個 requirement node；
  - `wg_verify_citations` 全過；`wg_coverage` 報告 analyst 域覆蓋；
  - 三個 requirement node 狀態交使用者 review（confirm/reject）。
- [ ] 5. Commit（如有 wagui 產物變更）：`chore(analyst): wagui spec/impl-note 收尾`。

---

## Self-Review 記錄

- **Spec coverage**：設計 D1（analyst 套件）→ Task 2；D2（sources 客戶端）→ Task 1；
  D3（字尾解析）→ Task 1；D4（工具）→ Task 2；D5（registry tag）→ Task 2；
  D6（audit）→ Task 3；D7（Decimal/標註）→ Global Constraints＋Task 1/2 測試。
  使用者兩個需求（共識工具＋覆蓋盤點）分別對應 Task 1-2 與 Task 3。✓
- **Type consistency**：`AnalystConsensus`/`EpsEstimate`/`RatingDistribution`/`AuditRow`
  在 Task 1/2/3 間籤名一致；`get_consensus` 回 `AnalystConsensus | None` 貫穿三層。✓
- **步驟粒度**：每步單一動作＋可檢查結果（測試跑/綠/commit）。✓
- **Review Focus 對應**：六項分別在 Task 1 step 6（握手鎖、404 body 判斷）、
  Task 2（tag、265 斷言、format）、Task 3 step 3（跨網域注釋）、Global Constraints（Decimal）。✓