# 法人共識資料（Yahoo analyst consensus）實施計劃

日期：2026-12-24
狀態：待使用者 review

**For agentic workers:** 每個 task 独立完成、独立 commit；步骤是checkbox逐项执行；测试先行
（先写失败测试→跑确认失败→实作→跑确认通过→commit）。遇到与本计划不符的实况，停下来回报，
不要自行变更设计。

## Goal

新增 `get_analyst_consensus(symbol)` MCP 工具（Yahoo Finance quoteSummary v10：法人共识
EPS 预估、目标价、评等、覆盖人数），附 watchlist 覆盖盘点脚本 `python -m bawan.analyst.audit`。

## Architecture

- `bawan/sources/yahoo_analyst/`：Yahoo 专用客户端（cookie+crumb 握手、quoteSummary 抓取、
  纯函数 parse、后缀解析 .TW→.TWO fallback）。重用 `TWSEAPIClient.fetch_bytes()` 获得
  throttle/breaker/cache/single-flight（throttle_key → yahoo.com 独立节流桶）。
- `bawan/analyst/`：新 tool-domain 套件（`register_tools(registrar, client)` 模式）＋
  `audit.py` 覆盖盘点脚本。
- `bawan/platform/registry.py`：`SOURCES` 加 `yahoo`、`SOURCE_TAGS` 加 `bawan.analyst → {yahoo}`。

## Tech Stack

Python 3.12、FastMCP（ToolRegistrar 模式）、requests（经 TWSEAPIClient）、SQLAlchemy
（仅 audit 脚本读 watchlist 表）、pytest（markers: offline/integration）、ruff（line-length 100）。

## Spec

- 设计文件：`docs/superpowers/specs/2026-12-24-analyst-consensus-design.md`（D1–D7 决策与理由）
- wagui spec store：`.wagui/stores/bawan/` nodes `bawan.analyst.consensus`、
  `bawan.analyst.coverage-audit`、`bawan.analyst.source-tag`
- 实测 fixture：`tests/fixtures/yahoo_analyst/quoteSummary_2330_tw.json`、
  `tests/fixtures/yahoo_analyst/quoteSummary_3529_two.json`（2026-12-24 真实 API 响应）

## Global Constraints

- 金额/分数一律 `Decimal(str(raw))`（raw 为 float；禁止 float 算术）。
- 使用者面向文字一律繁体中文；工具输出尾行必须标注「Yahoo Finance 第三方彙總（非交易所官方）」＋快照时间。
- 不新增第三方依赖（requests 已经由 TWSEAPIClient 引入）。
- 型态类别一律 `@dataclass(frozen=True)`（repo 惯例）。
- 工具注册必须经 `ToolRegistrar`（`register_tools(registrar, client=None)` 签名），
  不直接裸用 FastMCP（否则丢 output_schema=None/READ_ONLY/tags 默认值）。
- pytest 预设 `-m "not integration"`；真实 API 测试必须标 `@pytest.mark.integration`。
- 除 `registry.py`（SOURCES/SOURCE_TAGS 两行）与 `tests/macro/test_tools_registration.py`
  （工具总数断言）外，不修改其他网域程式码。
- ruff：line-length 100、select E/W/F/I/B/C4/UP；commit 前 `ruff check` 须干净。
- commit message 风格跟随 `git log --oneline -10` 现有惯例。

## Review Focus（reviewer 特别注意）

1. cookie/crumb 握手的执行绪安全：`YahooAnalystClient` 自有 handshake 快取须 `threading.Lock`
   保护（TWSEAPIClient 本身 thread-safe，但握手状态是我们自己的）。
2. 404 侦测：`fetch_bytes` 只回 bytes 不回 status code → 必须靠 body JSON
   `quoteSummary.error.code == "Not Found"` 判断「Yahoo 无此代号」；非 JSON body（HTML 封锁页）
   是另一种错误，不可混为 404。
3. `show_only_sources` 语义：yahoo 是独立 tag（`bawan.analyst` 套件），关闭 twse/tpex
   不得影响 `get_analyst_consensus` 可见性。
4. 全域工具总数断言 264→265（`tests/macro/test_tools_registration.py`）。
5. Decimal 转换必须 `Decimal(str(raw))`，不可 `Decimal(raw)`。
6. `audit.py` 跨网域 import（`bawan.portfolio.watchlist`）须附注释说明理由
   （import-linter 无契约禁止；先例 research→technical 有 P3c R6 注解除外说明）。

---

## Task 1: Yahoo analyst 客户端（bawan/sources/yahoo_analyst/）

**Files:**
- Create: `bawan/sources/yahoo_analyst/__init__.py`、`bawan/sources/yahoo_analyst/client.py`
- Create: `tests/analyst/test_client.py`、`tests/analyst/test_live.py`
- 使用既有 fixture：`tests/fixtures/yahoo_analyst/quoteSummary_2330_tw.json`、
  `tests/fixtures/yahoo_analyst/quoteSummary_3529_two.json`

**Interfaces:**
- Consumes: `bawan.platform.api_client.TWSEAPIClient`（`get_instance()`、
  `fetch_bytes(url, params=None, headers=None, timeout=30.0, cache_ttl=0) -> bytes`）；
  `bawan.platform.exceptions` 的 `InvalidArgument`（若存在则用，否则 `ValueError`——以
  `grep -rn "class InvalidArgument" bawan/` 确认）。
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
      symbol: str                    # 解析后完整符号，如 "2330.TW"
      currency: str                  # financialCurrency，如 "TWD"
      current_price: Decimal | None
      target_mean: Decimal | None
      target_median: Decimal | None
      target_high: Decimal | None
      target_low: Decimal | None
      recommendation_key: str | None       # "strong_buy" ...
      recommendation_mean: Decimal | None  # 1(强买)–5(卖出)
      analyst_count: int | None
      distribution: RatingDistribution | None
      eps_estimates: tuple[EpsEstimate, ...]  # 顺序 0q, +1q, 0y, +1y

  def parse_consensus(payload: dict, symbol: str) -> AnalystConsensus: ...
  def resolve_symbol(symbol: str) -> tuple[str, ...]: ...
      # "2330" → ("2330.TW", "2330.TWO")；"2330.TW" → ("2330.TW",)；
      # 输入先 strip().upper()；已含 .TW/.TWO 后缀照字用；其他后缀原样单元素回传。

  class YahooAnalystClient:
      def __init__(self, api_client: TWSEAPIClient | None = None) -> None: ...
      def get_consensus(self, symbol: str) -> AnalystConsensus | None: ...
      # None = Yahoo 查无此代号（所有候选都 404）；200 但栏位 null = 命中但稀疏（由上层判断）。
      # 其他上游错误（非 JSON、网络失败）直接抛出（经 TWSEAPIClient/requests 异常）。
  ```
- `bawan/sources/yahoo_analyst/__init__.py` 导出：`AnalystConsensus, EpsEstimate,
  RatingDistribution, YahooAnalystClient`。

**Steps:**

- [ ] 1. `mkdir -p tests/analyst`；写 `tests/analyst/test_client.py` 失败测试：
  - `test_parse_2330`：载 fixture `quoteSummary_2330_tw.json` → `parse_consensus(payload, "2330.TW")`，
    断言：`analyst_count == 35`、`recommendation_key == "strong_buy"`、
    `recommendation_mean == Decimal("1.30556")`、`target_mean == Decimal("3422.7144")`、
    `target_median == Decimal("3358.0")`、`target_high == Decimal("5000.0")`、
    `target_low == Decimal("2700.0")`、`current_price == Decimal("2120.0")`、
    `currency == "TWD"`、distribution 0m 期 `strong_buy=9, buy=26, hold=1, sell=0, strong_sell=0`、
    eps 0q `avg == Decimal("33.14312")`、`number_of_analysts == 21`。
    （以 fixture 实际值为准，先 `python3 -c "import json; ..."` 核对再写断言。）
  - `test_parse_3529_two`：fixture `quoteSummary_3529_two.json` → `analyst_count == 7`、
    `target_mean == Decimal("3792.8572")`、eps 四期 avg 分别
    `9.56684 / 10.74823 / 33.67637 / 45.41534`（同样先核对 fixture）。
  - `test_resolve_symbol`：`"2330"→("2330.TW","2330.TWO")`、`" 3529 "→("3529.TW","3529.TWO")`、
    `"2330.tw"→("2330.TW",)`、`"3529.TWO"→("3529.TWO",)`。
- [ ] 2. 跑 `pytest tests/analyst/test_client.py -x` 确认失败（ImportError）。
- [ ] 3. 实作 `bawan/sources/yahoo_analyst/client.py`：dataclasses、`parse_consensus`
  （raw/fmt dict 取 `raw` → `Decimal(str(raw))`；缺失/null → None；eps 期序固定
  `0q, +1q, 0y, +1y`）、`resolve_symbol`。
- [ ] 4. 跑 `pytest tests/analyst/test_client.py -x` 确认 parse/resolve 测试通过。
- [ ] 5. 写握手/fetch 失败测试（monkeypatch `TWSEAPIClient.fetch_bytes` 回假 bytes）：
  - 成功路径：handshake（GET `https://fc.yahoo.com/` 取 cookie → GET getcrumb 取 crumb）后
    GET quoteSummary（URL 含 `modules=financialData,earningsTrend,recommendationTrend&crumb=`）
    → 回 `AnalystConsensus`。
  - fallback：`.TW` 请求回 `{"quoteSummary":{"error":{"code":"Not Found","httpStatus":404}}}`、
    `.TWO` 回正常 payload → `get_consensus("3529")` 回 `.TWO` 的共识。
  - 全 404：两候选都回 Not Found → `get_consensus("9999")` 回 `None`。
  - 非 JSON body（如 `b"<html>blocked</html>"`）→ 抛出（非静默 None）。
  - 握手快取：连续两次 `get_consensus` 只握手一次（fetch_bytes 呼叫次数断言）。
- [ ] 6. 跑测试确认失败，实作 `YahooAnalystClient`：
  - 专属 `requests.Session`（cookie jar）＋`threading.Lock` 保护 `_ensure_handshake()`；
    crumb 失效/非 JSON 回应时重握手一次再抛。
  - quoteSummary 走 `self._api.fetch_bytes(url, params=..., headers={"Cookie": <session cookie 序列>,
    "User-Agent": <浏览器 UA>}, cache_ttl=86400)`；握手请求 `cache_ttl=0`。
  - 404 判断：body JSON `quoteSummary.error.code == "Not Found"` → 下一候选。
  - 解析结果 in-process dict 网存（裸代号→完整符号），不加 TTL。
- [ ] 7. 写 `tests/analyst/test_live.py`：`@pytest.mark.integration` 真实 smoke——
  `get_consensus("2330")` 非 None 且 `analyst_count` 为正整数（不硬断言数值）。
- [ ] 8. `pytest tests/analyst/ -x`（非 integration）全绿；`ruff check bawan/sources/yahoo_analyst tests/analyst`。
- [ ] 9. Commit：`feat(sources): Yahoo analyst consensus 客户端（quoteSummary v10＋后缀解析）`。

## Task 2: MCP 工具 get_analyst_consensus（bawan/analyst/）

**Files:**
- Create: `bawan/analyst/__init__.py`、`bawan/analyst/tools.py`
- Create: `tests/analyst/test_tools.py`
- Modify: `bawan/platform/registry.py`（SOURCES ＋ `SOURCES["yahoo"] = "Yahoo 奇摩股市（Yahoo Finance）"`；
  SOURCE_TAGS ＋ `SOURCE_TAGS["bawan.analyst"] = frozenset({"yahoo"})`）
- Modify: `tests/macro/test_tools_registration.py`（:58 工具总数 264 → 265）

**Interfaces:**
- Consumes: Task 1 的 `YahooAnalystClient.get_consensus(symbol) -> AnalystConsensus | None`；
  `bawan.platform.decorators.handle_api_errors`；`bawan.platform.registry.ToolRegistrar`。
- Produces:
  ```python
  # bawan/analyst/tools.py
  def format_consensus(consensus: AnalystConsensus) -> str: ...
      # 中文格式化（纯函数，可测）：覆盖人数、评等（key 映射中文＋recommendationMean/5）、
      # 评等分布（近月）、目标价 mean/median/high/low、现价与隐含空间、分期 EPS 预估
      # （0q/+1q/0y/+1y 的 avg 与家数、yearAgoEps 成长）、尾行来源标注＋快照时间。
  def register_tools(registrar: "ToolRegistrar", client=None) -> None:
      # 内部 @registrar.tool + @handle_api_errors() 注册 get_analyst_consensus(symbol: str) -> str
  # bawan/analyst/__init__.py
  def register_tools(registrar: "ToolRegistrar", client=None) -> None: ...  # 转发 tools
  ```

**Steps:**

- [ ] 1. 写 `tests/analyst/test_tools.py` 失败测试（FakeMCP/ToolRegistrar 模式，参照
  `tests/contract/` 现有写法——先读一个现有 contract test 照搬骨架）：
  - 工具 `get_analyst_consensus` 有注册；tags == `{"yahoo"}`。
  - `format_consensus`（用 fixture parse 出的共识）：输出含「Yahoo Finance」「第三方彙總」、
    目标价数字、EPS 数字、快照时间；不含原始英文 key（如 `strong_buy` 未映射）。
  - miss 路径：fake client 回 None → 工具抛 `InvalidArgument`（或 `handle_api_errors`
    转 ToolError）且中文讯息含「Yahoo 查無此代號」。
- [ ] 2. 跑测试确认失败。
- [ ] 3. 实作 `bawan/analyst/tools.py` ＋ `__init__.py`；改 `registry.py` 两行；
  改 macro 总数断言 265。
- [ ] 4. `pytest tests/analyst/test_tools.py tests/macro/ -x` 全绿。
- [ ] 5. 检查 `README.md`（及 `docs/` 内工具清单）是否有工具列表——有则补 `get_analyst_consensus`
  条目与 yahoo 来源说明；没有则跳过。
- [ ] 6. `ruff check bawan/analyst tests/analyst bawan/platform/registry.py`；
  `pytest tests/macro -x`。
- [ ] 7. Commit：`feat(analyst): get_analyst_consensus 工具＋yahoo source tag`。

## Task 3: watchlist 覆盖盘点脚本（bawan/analyst/audit.py）

**Files:**
- Create: `bawan/analyst/audit.py`
- Create: `tests/analyst/test_audit.py`

**Interfaces:**
- Consumes: Task 1 的 `YahooAnalystClient.get_consensus`；
  `bawan.portfolio.watchlist.WATCHLISTS / WATCHLIST_ITEMS`（跨网域 import，加注释：
  「仅读表定义；import-linter 无契约禁止 analyst→portfolio 资料层；先例 P3c R6」）；
  `bawan.platform.db.read_only_session_scope / create_engine_from_settings`；
  `bawan.platform.config` settings（engine 组法对齐 `bawan/screening/__init__.py:24-30`）。
- Produces:
  ```python
  # bawan/analyst/audit.py
  @dataclass(frozen=True)
  class AuditRow:
      symbol: str                    # 输入代号
      resolved: str | None           # 解析后符号（miss 时 None）
      status: str                    # "hit" | "thin" | "miss"
      analyst_count: int | None
      eps_0y: Decimal | None
      eps_plus_1y: Decimal | None
      target_mean: Decimal | None
      recommendation_key: str | None
      note: str                      # miss/thin 原因说明

  def audit_symbols(symbols: Sequence[str], fetcher: Callable[[str], AnalystConsensus | None],
                    *, thin_threshold: int = 3) -> list[AuditRow]: ...
  def collect_watchlist_symbols(engine: Engine, watchlist_name: str) -> list[str]: ...
      # 表不存在 → 抛 ValueError（中文：watchlist 尚未建立）
  def format_audit_report(rows: list[AuditRow]) -> str: ...  # 表格＋末尾 hit/thin/miss 统计与覆盖率

  # __main__: argparse --watchlist NAME（预设读全部 watchlist 汇总）或位置参数 symbols...
  # python -m bawan.analyst.audit --watchlist <name>
  ```

**Steps:**

- [ ] 1. 写 `tests/analyst/test_audit.py` 失败测试（fake fetcher，不打真实 API）：
  - hit（35 人）/thin（2 人 < 3）/miss（None）分类正确；`thin_threshold` 可注入。
  - miss 时 `resolved is None`、note 含「查無」。
  - `format_audit_report` 含统计摘要（hit/thin/miss 家数、覆盖率百分比）。
  - `collect_watchlist_symbols`：in-memory sqlite ＋ `ensure_schema(METADATA)` ＋ 插入
    watchlist/items → 取回 symbols 字母序去重；空 watchlist → ValueError 中文。
- [ ] 2. 跑测试确认失败。
- [ ] 3. 实作 `audit.py`（纯函数＋`__main__` DB 读取；DB 读取部分以 `collect_watchlist_symbols`
  保持可测）。
- [ ] 4. `pytest tests/analyst/test_audit.py -x` 全绿。
- [ ] 5. 真实烟测（可选、需网路）：`python -m bawan.analyst.audit 2330 3529 9999`
  确认输出 hit/thin/miss 合理（若本机 bawan.db 无 watchlist 表则只用命令列模式）。
- [ ] 6. `ruff check bawan/analyst tests/analyst`。
- [ ] 7. Commit：`feat(analyst): watchlist 法人共识覆盖盘点脚本`。

## Task 4: 全量回归＋integration smoke＋wagui 收尾

**Files:**
- Modify: 无预期（若回归失败才修）

**Steps:**

- [ ] 1. `pytest -x -q`（非 integration 全量；预期含 macro 265 断言全绿）。
- [ ] 2. `pytest tests/analyst/test_live.py -m integration -v`（真实 Yahoo API smoke；
  若网路封锁则记录并跳过，不阻塞）。
- [ ] 3. `ruff check .`；`lint-imports`（13 契约全过）。
- [ ] 4. wagui 收尾（.wagui/stores/bawan）：
  - `wg_scan` 更新 facts；
  - 新增 impl-note node（type: impl-note）记录实作位置：
    `bawan/sources/yahoo_analyst/client.py`、`bawan/analyst/{__init__,tools,audit}.py`、
    `registry.py` 变更，edges 连回三个 requirement node；
  - `wg_verify_citations` 全过；`wg_coverage` 报告 analyst 域覆盖；
  - 三个 requirement node 状态交使用者 review（confirm/reject）。
- [ ] 5. Commit（如有 wagui 产物变更）：`chore(analyst): wagui spec/impl-note 收尾`。

---

## Self-Review 记录

- **Spec coverage**：设计 D1（analyst 套件）→ Task 2；D2（sources 客户端）→ Task 1；
  D3（后缀解析）→ Task 1；D4（工具）→ Task 2；D5（registry tag）→ Task 2；
  D6（audit）→ Task 3；D7（Decimal/标注）→ Global Constraints＋Task 1/2 测试。
  用户两个需求（共识工具＋覆盖盘点）分别对应 Task 1-2 与 Task 3。✓
- **Type consistency**：`AnalystConsensus`/`EpsEstimate`/`RatingDistribution`/`AuditRow`
  在 Task 1/2/3 间签名一致；`get_consensus` 回 `AnalystConsensus | None` 贯穿三层。✓
- **步骤粒度**：每步单一动作＋可检查结果（测试跑/绿/commit）。✓
- **Review Focus 对应**：六项分别在 Task 1 step 6（握手锁、404 body 判断）、
  Task 2（tag、265 断言、format）、Task 3 step 3（跨网域注释）、Global Constraints（Decimal）。✓