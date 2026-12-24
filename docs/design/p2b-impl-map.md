# P2b implementation map — TAIFEX derivatives port (17 nodes)

> Collected 2026-12-13 (researcher run `del_mxldi5xl_jgri` PART 1–3 + orchestrator tool-side inventory). Reference = `../TWSEMCPServer/` @ 3e5788a; target = `bawan-mcp/` HEAD 3963768. Node list + src ranges: `bawan/p2-node-map.md:205-256`. Plan: `../../../docs/design/2026-12-13-bawan-p2b-derivatives-plan.md`; worker contract: `bawan/p2b-porting-contract.md`.

# P2b Porting Inventory — TAIFEX derivatives: TWSEMCPServer → bawan-mcp (bawan.derivatives)

Date 2026-12-13. Reference repo: /mnt/md0/raid0_home/sensei/works/stock/TWSEMCPServer (read-only). Target repo: /mnt/md0/raid0_home/sensei/works/stock/bawan-mcp (read-only). All line numbers verified 2026-12-13. This file is the only artifact written.

## PART 1 — REFERENCE SIDE (TWSEMCPServer/)

### 1.1 utils/taifex.py (167 lines) — TAIFEX client helpers
Intra-repo imports: `from .date_helper import taipei_today` (re-exported); `from .deadline import time_budget`. Stdlib: csv, io, datetime(date/datetime/timedelta), typing(Callable, List, Optional, Tuple, TypeVar, Union).

Module constants (worth porting):
- :19 `TAIFEX_HEADERS` = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", "Accept": "application/json"} — browser UA required (default UA gets HTML back)
- :24 `TAIFEX_DOWNLOAD_BASE` = "https://www.taifex.com.tw/cht/3"
- :30 `TAIFEX_CACHE_TTL` = 300
- :34 `LATEST_LOOKBACK_DAYS` = 12
- :37 `LATEST_LOOKUP_BUDGET` = 60
- ~:39 `ParsedCsv` = Tuple[List[str], List[List[str]]] (type alias)
- :40 `T = TypeVar("T")`
- :152 `SSF_LISTS_URL` = "https://openapi.taifex.com.tw/v1/SSFLists"
- :153 `SSF_LISTS_CACHE_TTL` = 6 * 3600

Functions (exact signatures):
- :43 `def parse_yyyymmdd(value: str) -> datetime` — strptime "%Y%m%d"
- :47 `def parse_date_range(start_date: str, end_date: str, max_span_days: int) -> Union[Tuple[datetime, datetime], str]` — validates the pair; returns (start_dt, end_dt) or an error-message str
- :73 `def decode_and_parse_csv(body: bytes) -> Optional[ParsedCsv]` — cp950 decode; None when body is HTML (no-data/rejected page)
- :104 `def fetch_period(fetch: Callable[[datetime, datetime], Optional[T]], start_date: str, end_date: str, max_span_days: int, is_complete: Optional[Callable[[T], bool]] = None) -> Tuple[Optional[T], str, Optional[str]]` — both dates empty ⇒ walk back ≤ LATEST_LOOKBACK_DAYS days under time_budget(LATEST_LOOKUP_BUDGET) for the latest trading day; returns (data, label, error); label like "20261208（最新交易日）"
- :140 `def download_form(start_dt: date, end_dt: date, **extra: str) -> dict` — {"queryStartDate": f"{start_dt:%Y/%m/%d}", "queryEndDate": f"{end_dt:%Y/%m/%d}", **extra}
- :145 `def is_contract_code(value: str) -> bool` — value.isascii() and value.replace("_", "").isalnum()
- :156 `def is_stock_code(value: str) -> bool` — value[:1].isdigit()
- :161 `def stock_futures_contracts(client, stock_code: str) -> List[Tuple[str, str]]` — client.fetch_json(SSF_LISTS_URL, headers=TAIFEX_HEADERS, cache_ttl=SSF_LISTS_CACHE_TTL); raises ValueError(f"SSFLists 回傳格式已變更: {str(rows)[:120]}") if not list; returns [(Contract.strip(), StockName.strip())] where StockCode == stock_code

### 1.2 sources/taifex/ (6 files; __init__.py is a 1-line docstring)

#### sources/taifex/download.py (61 lines) — shared download-page gateway base
Intra-repo imports: utils.api_client.TWSEAPIClient; utils.errors.UpstreamFormatError; utils.parse(decimal_or_none, int_or_none); utils.taifex(TAIFEX_CACHE_TTL, TAIFEX_HEADERS, decode_and_parse_csv, download_form); ..columns.column_index. Stdlib: datetime, decimal.Decimal, typing.
- :27 `def download_table(client: TWSEAPIClient, url: str, source: str, required: Sequence[str], start: date, end: date, **form: str) -> Optional[Tuple[Dict[str, int], List[List[str]]]]` — client.fetch_bytes(url, method="POST", headers=TAIFEX_HEADERS, data=download_form(start, end, **form), cache_ttl=TAIFEX_CACHE_TTL); decode_and_parse_csv→None passthrough; column_index([h.strip() for h in header], required, source); row shorter than widest col → UpstreamFormatError(f"{source} 資料列只有 {len(r)} 欄，讀不到第 {width} 欄：{r}")
- :46 `def trade_date(value: str, source: str) -> date` — strptime "%Y/%m/%d", else UpstreamFormatError(f"{source} 日期格式已變更：{value!r}")
- :54 `def number(value: str) -> Optional[Decimal]` = decimal_or_none
- :59 `def count(value: str) -> Optional[int]` = int_or_none

#### sources/taifex/daily_report.py (134 lines) — futDataDown/optDataDown daily quotes
Intra-repo imports: .download(count, download_table, number, trade_date); utils.taifex.TAIFEX_DOWNLOAD_BASE; platform TWSEAPIClient.
Constants :26-33: FUT_DATA_DOWN_URL = f"{TAIFEX_DOWNLOAD_BASE}/futDataDown"; OPT_DATA_DOWN_URL = f"{TAIFEX_DOWNLOAD_BASE}/optDataDown"; ALL_CONTRACTS = "all"; REGULAR_SESSION = "一般"; QUOTE_FIELDS = ("交易日期","契約","到期月份(週別)","開盤價","最高價","最低價","收盤價","成交量","結算價","未沖銷契約數","最後最佳買價","最後最佳賣價","交易時段"); FUTURES_FIELDS = QUOTE_FIELDS + ("漲跌價","漲跌%"); OPTIONS_FIELDS = QUOTE_FIELDS + ("履約價","買賣權")
- :37 `@dataclass(frozen=True) class FuturesQuote` — day: date, contract: str, month: str, open/high/low/close: Optional[Decimal], change: Optional[Decimal], change_pct: str, volume: Optional[int], settlement: Optional[Decimal], open_interest: Optional[int], best_bid/best_ask: Optional[Decimal], session: str
- :56 `@dataclass(frozen=True) class OptionQuote` — day, contract, month, strike: Optional[Decimal], call_put: str, open/high/low/close, volume, settlement, open_interest, best_bid, best_ask, session (no change/change_pct)
- :74 `def futures_quotes(client: TWSEAPIClient, contract: str, start: date, end: date) -> Optional[List[FuturesQuote]]` — download_table(client, FUT_DATA_DOWN_URL, "futDataDown", FUTURES_FIELDS, start, end, down_type="1", commodity_id=contract, commodity_id2="")
- :101 `def option_quotes(client: TWSEAPIClient, contract: str, start: date, end: date) -> Optional[List[OptionQuote]]` — same with OPT_DATA_DOWN_URL/"optDataDown"/OPTIONS_FIELDS
- :128 `def has_regular_session(quotes: Sequence[Union[FuturesQuote, OptionQuote]]) -> bool` — any(q.session == REGULAR_SESSION); used as fetch_period is_complete (download page lists today with only 盤後 rows during session)

#### sources/taifex/institutional.py (175 lines) — 三大法人, 5 download pages
Intra-repo imports: .download(count, download_table, number, trade_date); utils.taifex.TAIFEX_DOWNLOAD_BASE.
URLs :30-34: TOTAL_TABLE_DATE_DOWN_URL, FUT_AND_OPT_DATE_DOWN_URL, FUT_CONTRACTS_DATE_DOWN_URL, OPT_CONTRACTS_DATE_DOWN_URL, CALLS_AND_PUTS_DATE_DOWN_URL (all f"{TAIFEX_DOWNLOAD_BASE}/<pageName>")
- :37 `def long_short_fields(unit: str, prefix: str = "") -> tuple` — 12 names: 多方交易口數, 多方交易契約金額({unit}), 空方交易口數, 空方交易契約金額({unit}), 多空交易口數淨額, 多空交易契約金額淨額({unit}), 多方未平倉口數, 多方未平倉契約金額({unit}), 空方未平倉口數, 空方未平倉契約金額({unit}), 多空未平倉口數淨額, 多空未平倉契約金額淨額({unit})
- :47 `BUY_SELL_FIELDS` (callsAndPuts page)
- :55 `@dataclass(frozen=True) class Positions` — long_volume, long_value, short_volume, short_value, net_volume, net_value, long_oi, long_oi_value, short_oi, short_oi_value, net_oi, net_oi_value (Optional[int]/Optional[Decimal]; amounts Decimal-as-published)
- :73 `IdentityPositions` (day, identity, positions); :81 `SplitPositions` (day, identity, futures: Positions, options: Positions); :90 `ContractPositions` (day, contract, identity, positions, call_put: str = "")
- :99 `def _positions(r, col, names) -> Positions` (private)
- :112 `def institutional_totals(client, start, end) -> Optional[List[IdentityPositions]]` — totalTableDateDown, unit=百萬元
- :127 `def institutional_split(client, start, end) -> Optional[List[SplitPositions]]` — futAndOptDateDown, unit=千元, prefixes "期貨"/"選擇權"
- :143 `def _contract_positions(client, url, source, start, end, code: str, call_put: bool)` (private) — POST commodityId=code; keys ("日期","商品名稱","身份別")+(("買賣權別",) if call_put)
- :160 `def futures_contract_positions(client, start, end, code: str = "")`; :166 `def option_contract_positions(client, start, end, code: str = "")`; :172 `def calls_puts_positions(client, start, end, code: str = "")` (call_put=True path)

#### sources/taifex/large_traders.py (73 lines)
Intra-repo imports: .download(count, download_table, trade_date).
:24 LARGE_TRADER_FUT_DOWN_URL; :25 LARGE_TRADER_OPT_DOWN_URL; :26 FIELDS = ("日期","商品(契約)","商品名稱(契約名稱)","到期月份(週別)","交易人類別","前五大交易人買方","前五大交易人賣方","前十大交易人買方","前十大交易人賣方","全市場未沖銷部位數") (+ "買賣權" for options)
- :31 `@dataclass(frozen=True) class LargeTraderPosition` — day, contract, name, month, trader_type: str ("0"=所有交易人,"1"=特定法人), top5_buy/top5_sell/top10_buy/top10_sell/market_oi: Optional[int], call_put: str = ""
- :45 `def _positions(client, url, source, start, end, options: bool)` (private); :66 `def futures_large_traders(client, start, end)`; :71 `def option_large_traders(client, start, end)` — options page rejects ≥1-year spans server-side

#### sources/taifex/put_call_ratio.py (52 lines)
:22 PC_RATIO_DOWN_URL; :23 FIELDS = ("日期","賣權成交量","買權成交量","買賣權成交量比率%","賣權未平倉量","買權未平倉量","買賣權未平倉量比率%")
- :27 `@dataclass(frozen=True) class PutCallRatioDay` — day, put_volume/call_volume: Optional[int], volume_ratio/oi_ratio: Optional[Decimal], put_oi/call_oi: Optional[int]
- :37 `def put_call_ratios(client: TWSEAPIClient, start: date, end: date) -> Optional[List[PutCallRatioDay]]` — server max span 30 days

#### sources/taifex/ticks.py (101 lines) — 每筆成交 zips (does NOT use download.py)
Intra-repo imports: utils.taifex(TAIFEX_DOWNLOAD_BASE, TAIFEX_HEADERS); utils.errors.UpstreamFormatError; ..columns.column_index. Stdlib: io, re, zipfile.
:29 PAGE_URL = f"{TAIFEX_DOWNLOAD_BASE}/dlFutPrevious30DaysSalesData"; :30 ZIP_BASE = "https://www.taifex.com.tw/file/taifex/Dailydownload/DailydownloadCSV"; :31 `_ZIP_RE` = re.compile(r"DailydownloadCSV/Daily_(\d{4})_(\d{2})_(\d{2})\.zip"); :33 PAGE_CACHE_TTL = 600; :34 ZIP_CACHE_TTL = 6 * 3600; :35 SOURCE = "期交所每筆成交 CSV"; :36 FIELDS = ("成交日期","商品代號","到期月份(週別)","成交時間","成交價格","成交數量(B+S)")
- :39 `class Trade(NamedTuple)` — date: str(YYYYMMDD), month: str, time: int(HHMMSS), price: float, volume: int
- :48 `def trading_days(client) -> List[str]` — GET page HTML, regex zip links, newest first (last 30 trading days)
- :58 `def _rows(client, day)` (private) — client.fetch_bytes(zip_url, headers=TAIFEX_HEADERS, timeout=120, cache_ttl=ZIP_CACHE_TTL); zipfile.ZipFile(io.BytesIO(body)); first member decode("cp950", errors="replace"); BadZipFile/IndexError → UpstreamFormatError
- :73 `def trades(client: TWSEAPIClient, day: str, contract: str) -> List[Trade]` — file order (night then day); skips rows where 商品代號 ≠ contract or "/" in month (calendar spreads)
- :97 `def products(client: TWSEAPIClient, day: str) -> List[str]` — sorted set of 商品代號

### 1.3 tools/taifex/ (10 tool modules + __init__.py)

tools/taifex/__init__.py (1 line): docstring only — `"""TAIFEX (期交所) tools from openapi.taifex.com.tw."""` — NO register_tools; registration is done by TWSEMCPServer/tools/__init__.py discovery (see 1.4).

Common module pattern (all 10 files): `def register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:` with `_client = client or TWSEAPIClient.get_instance()`; each tool is a nested `@mcp.tool` + `@handle_api_errors()` function returning str with a Chinese docstring (查詢…/回傳：/Args:).

#### daily_market_report.py (161 lines)
Intra-repo imports: utils(TWSEAPIClient, cap_rows, plain); toolkit(Limit, TradingDate, handle_api_errors); utils.taifex(fetch_period, is_stock_code, stock_futures_contracts); sources.taifex.daily_report(ALL_CONTRACTS, futures_quotes, has_regular_session, option_quotes). Stdlib: collections.defaultdict, typing.Optional. Also fastmcp.exceptions.ToolError.
- :21 MAX_SPAN_DAYS = 31; :24 MAX_OUTPUT_ROWS = 300
- :27 register_tools; :30 `def _fetch(gateway, contract: str)` (closure lambda start_dt,end_dt → gateway(_client, contract, …)); :33 `def _list_contracts`
- :45 `def get_daily_futures_market_report(contract: str = "TX", start_date: TradingDate = "", end_date: TradingDate = "") -> str` — futures daily quotes; stock/ETF code accepted via is_stock_code → stock_futures_contracts lists that stock's contracts
- :99 `def get_daily_options_market_report(contract: str = "TXO", start_date: TradingDate = "", end_date: TradingDate = "", contract_month: str = "", call_put: str = "", limit: Limit = 30) -> str` — options; per-day top-limit strikes by volume unless contract_month given

#### futures_position.py (62 lines)
Imports: sources.taifex.institutional(Positions, institutional_split); utils(cap_rows, plain); toolkit; utils.taifex(fetch_period).
- :18 MAX_SPAN_DAYS = 92; :19 MAX_OUTPUT_ROWS = 300; :22 `def _summary(p: Positions) -> str`
- :29 register_tools; :35 `def get_futures_institutional(start_date: TradingDate = "", end_date: TradingDate = "") -> str`

#### institutional_details.py (150 lines)
Imports (:14-19): sources.taifex.institutional(ContractPositions, calls_puts_positions, futures_contract_positions, option_contract_positions); utils.taifex(fetch_period, is_contract_code); utils(cap_rows, plain); toolkit.
- :25 MAX_SPAN_DAYS = 92; :27 MAX_OUTPUT_ROWS = 300
- :30 `def format_trader_rows(rows: List[ContractPositions], value_unit: str, side_labels: Sequence[str] = ("多", "空")) -> List[str]` (module-level public helper)
- :54 register_tools; :57 `def _query`; :79 `def _render`
- :88 `def get_institutional_traders_by_futures(contract: str = "", start_date: TradingDate = "", end_date: TradingDate = "") -> str`
- :108 `def get_institutional_traders_by_options(contract: str = "", start_date: TradingDate = "", end_date: TradingDate = "") -> str`
- :128 `def get_institutional_traders_calls_puts(contract: str = "", call_put: str = "", start_date: TradingDate = "", end_date: TradingDate = "") -> str`

#### institutional_general.py (58 lines)
Imports: sources.taifex.institutional(institutional_totals); utils.taifex(fetch_period); utils(cap_rows, plain); toolkit.
- :18 MAX_SPAN_DAYS = 92; :19 MAX_OUTPUT_ROWS = 300; :22 register_tools
- :27 `def get_institutional_general(start_date: TradingDate = "", end_date: TradingDate = "") -> str`

#### intraday.py (198 lines)
Imports: sources.taifex.ticks(Trade, products, trades, trading_days); utils.deadline.time_budget; utils.taifex(is_stock_code, stock_futures_contracts); toolkit(TradingDate, handle_api_errors).
Constants: :24 `Interval = Literal[1, 5, 15, 30, 60]`; :25 `Session = Literal["day", "night", "all"]`; :26 `SESSIONS = {"day": "日盤", "night": "夜盤", "all": "夜盤＋日盤"}`; :27 `DAY_START, DAY_END = 8 * 60 + 45, 13 * 60 + 45` (minutes since midnight); :28 `NIGHT_START, NIGHT_END = 15 * 60, 5 * 60`; :29 MAX_BARS = 300; :30 MAX_PARSED = 16; :33 INTRADAY_BUDGET = 120.
Module-level functions: :36 `def session_of(hhmmss: int) -> str`; :41 `def _contracts(volume: float) -> str`; :45 `def build_bars(ticks: List[Trade], interval: int, start_minute: int, end_minute: int) -> List[dict]`; :71 `def summarize(ticks: List[Trade]) -> str`; :89 `def format_session(label: str, ticks: List[Trade], interval: int, start_minute: int, end_minute: int) -> List[str]`.
- :105 register_tools; :113 `def _ticks(day, contract)` — thread-safe LRU (threading.Lock + OrderedDict, MAX_PARSED entries)
- :133 `def get_futures_intraday(contract: str = "TX", date: TradingDate = "", interval: Interval = 5, session: Session = "day", month: str = "") -> str` — decorated additionally with @time_budget(INTRADAY_BUDGET, …); day session 08:45–13:45, night 15:00–05:00 next day

#### large_traders_oi.py (119 lines)
Imports: sources.taifex.large_traders(LargeTraderPosition, futures_large_traders, option_large_traders); utils.taifex(fetch_period); utils(cap_rows, plain); toolkit.
- :22 MAX_SPAN_DAYS = 31; :23 MAX_OUTPUT_ROWS = 300; :25 `_TYPE_LABELS = {"0": "所有交易人", "1": "特定法人"}`; :27 `_SETTLE_LABELS = {"666666": "所有月份合計", "999912": "所有月份總計", "999999": "所有月份總計"}`; :30 `def month_label(code: str) -> str`; :35 `def _positions(r: LargeTraderPosition) -> str`; :41 register_tools
- :46 `def get_large_traders_futures_oi(contract: str = "TX", start_date: TradingDate = "", end_date: TradingDate = "") -> str`
- :82 `def get_large_traders_options_oi(contract: str = "TXO", call_put: str = "", start_date: TradingDate = "", end_date: TradingDate = "") -> str`

#### margin.py (96 lines) — openapi JSON, NO sources dependency
Imports: utils(TWSEAPIClient); toolkit(handle_api_errors); utils.taifex(TAIFEX_HEADERS).
- :9 `_INDEX_MARGIN_URL = "https://openapi.taifex.com.tw/v1/IndexFuturesAndOptionsMargining"`; :10 `_STOCK_MARGIN_URL = "https://openapi.taifex.com.tw/v1/SingleStockFuturesMargining"`
- :13 register_tools; :18 `def get_index_futures_margin(contract: str = "") -> str`; :57 `def get_stock_futures_margin(stock_code: str = "") -> str`
- Mechanism: `_client.fetch_json(_INDEX_MARGIN_URL, headers=TAIFEX_HEADERS)`; empty/non-list → "查無股價指數類保證金資料"; reply fields Date, Contract, ClearingMargin, MaintenanceMargin; contract filter = substring match on Contract, miss → lists available names.

#### options_analytics.py (109 lines) — openapi JSON, NO sources dependency
Imports: utils(TWSEAPIClient); toolkit(handle_api_errors); utils.taifex(TAIFEX_HEADERS).
- :9 `_DELTA_URL = "https://openapi.taifex.com.tw/v1/DailyOptionsDelta"`; :10 `_OI_CHANGE_URL = "https://openapi.taifex.com.tw/v1/va01"`
- :13 register_tools; :18 `def get_options_delta(contract: str = "TXO", contract_month: str = "", call_put: str = "") -> str`; :80 `def get_options_oi_change() -> str`
- Mechanism: fetch_json(_DELTA_URL, headers=TAIFEX_HEADERS); empty → "查無選擇權 Delta 資料"; blank contract → lists available contract codes.

#### put_call_ratio.py (60 lines)
Imports: sources.taifex.put_call_ratio(put_call_ratios); utils(TWSEAPIClient, plain); toolkit(TradingDate, handle_api_errors); utils.taifex(parse_date_range, taipei_today).
- :18 MAX_SPAN_DAYS = 30; :21 register_tools
- :27 `def get_put_call_ratio(start_date: TradingDate = "", end_date: TradingDate = "") -> str`
- NOTE: does NOT use fetch_period — default window = last 30 days (end = taipei_today(), start = end − 30d), validated via parse_date_range(start, end, MAX_SPAN_DAYS).

#### trading_statistics.py (103 lines) — openapi JSON, NO sources dependency
Imports: typing(Literal, Optional); fastmcp.FastMCP; utils(TWSEAPIClient); toolkit(handle_api_errors); utils.taifex(TAIFEX_HEADERS).
- :9 `_ANNUAL_URL = "https://openapi.taifex.com.tw/v1/AnnualTradingVolume"`; :11 `Market = Literal["futures", "options"]`; :12-15 `_MONTHLY_STATS_URLS = {"futures": ("期貨", "https://openapi.taifex.com.tw/v1/MonthlyTradingStatisticsFutures"), "options": ("選擇權", "https://openapi.taifex.com.tw/v1/MonthlyTradingStatisticsOptions")}`
- :18 register_tools; :23 `def get_annual_trading_volume(contract: str = "") -> str`; :62 `def get_monthly_trading_statistics(market: Market = "futures") -> str`

### 1.4 HTTP request mechanism (reference side)

Client: TWSEAPIClient (TWSEMCPServer/utils/api_client.py:36) — singleton via `get_instance()` classmethod; thread-safe throttle/locks/flight-stripping/memory response cache. TAIFEX calls always use ABSOLUTE URLs (base_url unused).
- :285 `def fetch_json(self, url: str, params: Optional[Dict[str, Any]] = None, timeout: float = APIConfig.DEFAULT_TIMEOUT, headers: Optional[Dict[str, str]] = None, json_body: Optional[Dict[str, Any]] = None, cache_ttl: float = 0) -> Any` — POST iff json_body given; cache_ttl > 0 served from memory.
- :316 `def fetch_bytes(self, url: str, data: Optional[Dict[str, Any]] = None, params: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None, timeout: float = APIConfig.DEFAULT_TIMEOUT, method: str = "GET", cache_ttl: float = 0, session: Optional[requests.Session] = None) -> bytes` — form POST via data; session ⇒ never cached.

Per source file request shape:
| Source | Call | URL | Payload | Response |
|---|---|---|---|---|
| download.py (all CSV sources) | client.fetch_bytes(url, method="POST", headers=TAIFEX_HEADERS, data=download_form(start, end, **extra), cache_ttl=TAIFEX_CACHE_TTL) | https://www.taifex.com.tw/cht/3/<page> | form: queryStartDate/queryEndDate (YYYY/MM/DD) + down_type/commodity_id/commodity_id2/commodityId | cp950 CSV bytes, or HTML alert page (→ decode_and_parse_csv None) |
| daily_report.py | via download_table | …/futDataDown (down_type="1"), …/optDataDown | + commodity_id, commodity_id2 | cp950 CSV |
| institutional.py | via download_table | …/totalTableDateDown, …/futAndOptDateDown, …/futContractsDateDown, …/optContractsDateDown, …/callsAndPutsDateDown | + commodityId (contract pages) | cp950 CSV |
| large_traders.py | via download_table | …/largeTraderFutPosition, …/largeTraderOptPosition | none extra | cp950 CSV |
| put_call_ratio.py | via download_table | …/putCallRatio | none extra | cp950 CSV |
| ticks.py | client.fetch_bytes GET: page (timeout default, cache_ttl=PAGE_CACHE_TTL=600) then zip (timeout=120, cache_ttl=ZIP_CACHE_TTL=6*3600), headers=TAIFEX_HEADERS | page …/cht/3/dlFutPrevious30DaysSalesData; zips https://www.taifex.com.tw/file/taifex/Dailydownload/DailydownloadCSV/Daily_YYYY_MM_DD.zip | none | HTML page (zip links) / ZIP of cp950 CSV |
| margin.py, options_analytics.py, trading_statistics.py | client.fetch_json(ABSOLUTE_URL, headers=TAIFEX_HEADERS) | https://openapi.taifex.com.tw/v1/{IndexFuturesAndOptionsMargining, SingleStockFuturesMargining, DailyOptionsDelta, va01, AnnualTradingVolume, MonthlyTradingStatisticsFutures, MonthlyTradingStatisticsOptions} | none (GET) | JSON list of dicts |
| utils/taifex.stock_futures_contracts | client.fetch_json(SSF_LISTS_URL, headers=TAIFEX_HEADERS, cache_ttl=SSF_LISTS_CACHE_TTL) | https://openapi.taifex.com.tw/v1/SSFLists | none | JSON list; fields Contract, StockCode, StockName |

Toolkit (TWSEMCPServer/toolkit/): `handle_api_errors(use_code_param: bool = False)` (toolkit/decorators.py:18) — any exception → ToolError(MSG_QUERY_FAILED); tool's own ToolError passes through; utils.errors.InvalidArgument → ToolError with own message. toolkit/params.py: `Limit = Annotated[int, Field(ge=1)]` :15; `Offset = Annotated[int, Field(ge=0)]` :16; `TradingDate = Annotated[str, Field(pattern=r"^(\d{8})?$"), AfterValidator(_calendar_date)]` :37; `RequiredTradingDate = Annotated[str, Field(pattern=DATE_PATTERN), AfterValidator(_calendar_date)]` :38.

Support helpers used by the TAIFEX set: utils/parse.py `decimal_or_none(value) -> Optional[Decimal]` :17, `int_or_none(value) -> Optional[int]` :25; utils/date_helper.py `taipei_today()`; utils/deadline.py `time_budget(seconds, hint)` context manager; sources/columns.py `column_index(fields, required, source) -> Dict[str, int]` :32 (raises UpstreamFormatError(f"{source} 欄位已變更，找不到 {missing}；目前欄位：{names}")); utils/formatters.py `printed(value, blank="--")` :174 (thousands separators), `plain(value, blank="-")` :182 (Decimal → f"{value:f}", no separators — TAIFEX CSV style), `truncate(text, n=100)` :193, `cap_rows(rows, limit, hint="請縮小查詢範圍") -> tuple[List[Any], str]` :238 (note "，僅顯示前 {limit} 筆（{hint}）" appended when rows dropped).

Registration (TWSEMCPServer/tools/__init__.py): SOURCES :28 (8 tags incl "taifex": "期交所"); SOURCE_TAGS :38 with `"tools.taifex": frozenset({"taifex"})` :54; `discover_tool_modules()` :172 (pkgutil over tools/*.py + tools/<pkg>/*.py; OpenAPI pass-through packages last); `register_all_tools(mcp, client=None)` :192 — fails fast if a module lacks register_tools; calls `module.register_tools(ToolRegistrar(mcp, tags=source_tags(module_path), registered=registered), client)`; server.py:43 `registered = register_all_tools(mcp, api_client)`.

---

# PART 2 — TARGET SIDE (bawan-mcp): P2a patterns to follow

Repo: /mnt/md0/raid0_home/sensei/works/stock/bawan-mcp (git head: "Task D5: otc tool group port"). Top level: bawan/, tests/, pyproject.toml, uv.lock, .venv/. bawan/ currently contains: __init__.py, market_data/, platform/, sources/ (NO derivatives/ yet).

## 2.1 register_tools convention (exact quote to mirror)

bawan/market_data/__init__.py:21:
    def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
        """Package entry point; body delegates: from . import company, etf, history, macro, market, mops, otc, realtime, trading — then each .register_tools(registrar, client)."""

Leaf-module pattern (identical to reference TWSEMCPServer/tools/taifex/*): `def register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:` + `_client = client or TWSEAPIClient.get_instance()` + nested `@mcp.tool` + `@handle_api_errors()` functions returning Chinese-doc'd str. Examples:
- bawan/market_data/history/simple.py:25 `from ...sources.twse.stock_day import stock_day_month`; register_tools at :37; `get_stock_history(stock_no: str, date: RequiredTradingDate)` :43.
- bawan/market_data/otc/index.py: TPEX_INDEX_URL const; `get_otc_index(limit: Limit = DEFAULT_DISPLAY_LIMIT, offset: Offset = 0)`; group __init__ bawan/market_data/otc/__init__.py:25 same delegating pattern as market_data/__init__.py:21.

## 2.2 Source-group layout (gateway module convention)

bawan/sources/<upstream>/<endpoint>.py — one file per upstream endpoint; frozen dataclasses + fetch function; tool layer wraps. Canonical example bawan/sources/twse/stock_day.py:
- Module docstring stating the upstream URL and reply shape; `STOCK_DAY_URL` const; `FIELDS` tuple; frozen dataclasses `StockDayRow`, `StockDayMonth`;
- `def stock_day_month(client: TWSEAPIClient, code: str, year: int, month: int) -> Optional[StockDayMonth]` — `client.fetch_json(URL, params=…, cache_ttl=month_cache_ttl(…))`.
Shared helpers: bawan/sources/columns.py:8 qualified_fields, :32 `column_index(fields, required, source) -> Dict[str, int]` (identical to reference); bawan/sources/caching.py:6-11 PAST_MONTH_CACHE_TTL=3600, CURRENT_MONTH_CACHE_TTL=120, PAST_DAY_CACHE_TTL=3600, LATEST_DAY_CACHE_TTL=600; :14 month_cache_ttl(year, month), :20 year_cache_ttl(year), :25 day_cache_ttl(date); bawan/sources/institutional.py holds shared `Trades` + `InstitutionalFlow` dataclasses (reused across markets).

## 2.3 Platform helper inventory (bawan/platform/, exact signatures)

- api_client.py:73 `class TWSEAPIClient`; :120 `get_instance()` classmethod; :329 `fetch_json(self, url, params=None, timeout=APIConfig.DEFAULT_TIMEOUT, headers=None, json_body=None, cache_ttl: float = 0) -> Any`; :359 `fetch_bytes(self, url, data=None, params=None, headers=None, timeout=…, method: str = "GET", cache_ttl: float = 0, session=None) -> bytes`. Signatures IDENTICAL to reference TWSEMCPServer/utils/api_client.py:285/:316; docstrings already mention taifex.com.tw.
- decorators.py:24 `handle_api_errors(use_code_param: bool = False)` — InvalidArgument → ToolError with own message; any other exception → ToolError(MSG_QUERY_FAILED).
- formatters.py: :23 format_properties_with_values_multiline; :30 format_multiple_records; :116 printed(value, blank="--"); :133 plain(value, blank="-"); :143 truncate; :148 create_simple_list_formatter; :170 cap_rows(rows, limit, hint="請縮小查詢範圍") -> tuple[List[Any], str].
- params.py: :15 Limit, :16 Offset, :36 DATE_PATTERN, :37 TradingDate, :38 RequiredTradingDate (same as reference).
- parse.py: :17 decimal_or_none, :25 int_or_none, :33 float_or_none.
- date_helper.py: :17 taipei_today(); :30 roc_year_of; :35 roc_date; :44 roc_day; :50 slash_date; :55 parse_roc_date; :64 roc_to_ad; :91 ad_to_roc.
- errors.py: :14 InvalidArgument; :18 UpstreamFormatError; :22 DeadlineExceeded; :26 UpstreamUnavailable.
- deadline.py: :45 time_budget(seconds, hint="請稍後再試"); :62 request_timeout; :78 budget_exceeded.
- pagination.py: :25 DEFAULT_DISPLAY_LIMIT=50; :34 Page; :48 take; :53 Paged; :66 out_of_range; :69 span; :75 more.
- Also present: app, circuit_breaker, factory, http, http_transport, response_limit, server, structured, types, validation. bawan/platform/server.py:30 calls register_all_tools(mcp). bawan/platform/__init__.py empty.

## 2.4 Registry discovery / skip lines (bawan/platform/registry.py)

- READ_ONLY :30; SOURCES :40 (8 tags, includes "taifex": "期交所"); SOURCE_TAGS :54 — :56 `"bawan.derivatives": frozenset({"taifex"}),` IS ALREADY PRESENT; source_tags :66; enabled_sources :74; RegisteredTools :110; ToolRegistrar :122 with `.tool(name_or_fn=None, **kwargs)` :145; OPENAPI_PACKAGES :170.
- :177-178 `_INFRASTRUCTURE_PACKAGES = frozenset({"platform", "sources", "server", "prompts", "evals", "_meta"})`.
- discover_tool_modules :181-201 — scans bawan/ directories having __init__.py, skips _INFRASTRUCTURE_PACKAGES and "_"-prefixed dirs, sorted, OpenAPI packages last.
- register_all_tools :203-229 — fail-fast if a module lacks register_tools; calls `module.register_tools(ToolRegistrar(mcp, tags=source_tags(module_path), registered=registered), client)`.
- KEY FINDING: nothing in the registry excludes bawan.derivatives — the package simply does not exist yet. Creating bawan/derivatives/__init__.py exposing register_tools(registrar, client) is sufficient; NO registry.py modification needed (tag entry pre-placed).

## 2.5 Test patterns

- tests/contract/test_otc_index.py: `_StubClient` (pass-through) and `_FakeClient` with `fetch_json(self, url, params=None, **kwargs)` recording (url, params) and returning canned body. Registration: `mcp = FastMCP("t"); registered = RegisteredTools(); registrar = ToolRegistrar(mcp, tags=frozenset({"twse", "tpex"}), registered=registered); index.register_tools(registrar, client=client)`; tool access via `_fn(mcp, name)` = `asyncio.run(mcp.get_tool(name)).fn`. Asserts: set(registered.tags); recorded call URLs; exact rendered strings; pagination footers ("... 還有 3 筆，使用 offset=2 檢視更多", "offset=10 已超出範圍，櫃買指數資料共 3 筆。"); empty-reply message ("查無櫃買指數資料").
- tests/unit/test_stock_day.py: `_StubClient(resp)` with `fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0)` recording kwargs dicts; fixtures loaded via `json.loads((_FIXTURES / name).read_text(encoding="utf-8"))` from tests/fixtures/twse/; error assertions `pytest.raises(UpstreamFormatError, match="STOCK_DAY")`, match="日期格式已變更"; cache assertions `assert call["cache_ttl"] == month_cache_ttl(2026, 9)`.
- tests/conftest.py: autouse `block_network` fixture monkeypatches requests.Session.request — host not in {127.0.0.1, localhost, ::1} raises `AssertionError(f"blocked live network call to {url} in offline tests")`. Offline tests must never touch the network.
- tests/helpers.py: `scripted_server(*responses)` contextmanager — 127.0.0.1 ThreadingHTTPServer serving (status, body: bytes, content_type) tuples in order, repeating the last response forever; implements ONLY do_GET — no do_POST. TAIFEX CSV sources POST form data → tests for them need a stub client or a scripted_server extension.
- tests/fixtures/: cbc, mis, mops, ndc, sitca, tpex, twse (NO taifex fixtures yet).

## 2.6 Tooling / how tests run (pyproject.toml)

requires-python >=3.12. Deps: fastmcp==4.1.3, mcp>=2.3.0, requests>=2.32.4, starlette>=1.9.0, python-dotenv, pydantic. dev extras: pytest, ruff==0.17.1.
[tool.pytest.ini_options]: testpaths=["tests"]; markers=["offline: unit/contract test that must not hit a live API"]; addopts="-m 'not integration'".
[ruff]: line-length=100, target-version py312.
uv.lock + .venv/bin/pytest present; uv at /home/sensei/.local/bin/uv → run tests via `uv run pytest` or `.venv/bin/pytest`.

---

# PART 3 — Dependency graph & parallel execution plan (17 units)

Unit IDs: U1 = utils/taifex.py helpers ("client helpers" unit); U2–U7 = 6 source files; U8–U17 = 10 tool files. TWSEAPIClient itself is ALREADY PORTED (bawan/platform/api_client.py — fetch_json/fetch_bytes signatures identical), so the client is a pre-existing dependency, not a port unit.

## 3.1 Dependency graph (topological order)

```
LAYER 0 — already exists in bawan-mcp (no work):
  TWSEAPIClient (bawan/platform/api_client.py:73/329/359)
  column_index (bawan/sources/columns.py:32)   parse helpers (bawan/platform/parse.py)
  formatters/params/errors/date_helper/deadline/pagination/caching (bawan/platform/*, bawan/sources/caching.py)

LAYER 1 — U1 helpers:  utils/taifex.py (167 lines)
  → bawan/sources/taifex/helpers.py  (NEW; public: tools import TAIFEX_HEADERS, fetch_period,
    parse_date_range, taipei_today, is_contract_code, is_stock_code, stock_futures_contracts from it)
  deps: LAYER 0 only (TWSEAPIClient, deadline.time_budget, errors, TAIFEX_HEADERS/URL constants)
  ALSO create package: bawan/sources/taifex/__init__.py (1-line docstring) + bawan/derivatives/__init__.py scaffold.

LAYER 2 — U2 shared gateway:  sources/taifex/download.py (61 lines)
  → bawan/sources/taifex/download.py
  deps: U1 (download_form, decode_and_parse_csv), columns.column_index, errors.
  NOTE: every CSV source except U7 goes through download_table/download_form.

LAYER 3 — U3–U7 source modules (all parallel after LAYER 2):
  U3 daily_report.py (134)   deps U2  (FUT_DATA_DOWN_URL/optDataDown, futures_quotes/option_quotes/has_regular_session)
  U4 institutional.py (175)  deps U2  (5 download pages; institutional_totals/_split/_contract_positions)
  U5 large_traders.py (73)   deps U2  (futures_large_traders/option_large_traders)
  U6 put_call_ratio.py (52)  deps U2  (put_call_ratios)
  U7 ticks.py (101)          deps U1 only — does NOT use U2 (raw fetch_bytes GET page+zip, zipfile, cp950)

LAYER 4 — U8–U17 tool modules (all parallel after their U-source; NO tool imports another tool):
  U8  daily_market_report.py  (161) deps U1 + U3
  U9  futures_position.py     (62)  deps U1 + U4
  U10 institutional_details.py(150) deps U1 + U4   (owns module-level format_trader_rows — do NOT import from it elsewhere)
  U11 institutional_general.py(58)  deps U1 + U4
  U12 intraday.py             (198) deps U1 + U7 + deadline.time_budget
  U13 large_traders_oi.py     (119) deps U1 + U5
  U14 margin.py               (96)  deps U1 only (fetch_json + TAIFEX_HEADERS; no source module)
  U15 options_analytics.py    (109) deps U1 only (fetch_json + TAIFEX_HEADERS)
  U16 put_call_ratio.py tool  (60)  deps U1 + U6
  U17 trading_statistics.py   (103) deps U1 only (fetch_json + TAIFEX_HEADERS)

Critical path: L0 → U1 → U2 → {U3|U4|U5|U6|U7} → any L4 tool. U14/U15/U17 need only U1.
```

Target placement: sources → bawan/sources/taifex/*.py; tools → bawan/derivatives/*.py with bawan/derivatives/__init__.py exposing `register_tools(registrar, client)` delegating to all 10 modules (pattern of bawan/market_data/__init__.py:21). Registry: NO changes needed — registry.py:56 already has `"bawan.derivatives": frozenset({"taifex"})`; discover_tool_modules (:181) picks up any bawan/<dir> with __init__.py not in _INFRASTRUCTURE_PACKAGES.

## 3.2 Two-cluster parallel tool split (disjoint files)

SPLIT PRINCIPLE: cluster by upstream endpoint family — CSV download pages (www.taifex.com.tw/cht/3, via U2/U1) vs openapi.taifex.com.tw JSON (direct fetch_json). The clusters share ZERO files, including zero source files; both depend only on the LAYER 0 platform layer + LAYER 1 U1 helpers.

**Cluster A — institutional/CSV cluster (5 tools, 3 sources):**
- Sources: U4 institutional.py, U5 large_traders.py, U6 put_call_ratio.py (all U2-dependent).
- Tools: U9 futures_position, U10 institutional_details, U11 institutional_general, U13 large_traders_oi, U16 put_call_ratio tool.
- Shared trait: all use fetch_period + cap_rows/plain rendering of Positions/LargeTraderPosition/PutCallRatioDay dataclasses; MAX_SPAN_DAYS 30–92.

**Cluster B — quotes/intraday/openapi cluster (5 tools, 2 sources):**
- Sources: U3 daily_report.py, U7 ticks.py (U7 needs only U1).
- Tools: U8 daily_market_report, U12 intraday, U14 margin, U15 options_analytics, U17 trading_statistics.
- Shared trait: quote/tick rendering + 3 pure-openapi tools that need NO source module (only TAIFEX_HEADERS + fetch_json).

Shared foundation built FIRST (single worker, blocking for both clusters): U1 helpers + bawan/sources/taifex/__init__.py + bawan/sources/taifex/download.py (U2) + bawan/derivatives/__init__.py scaffold + bawan/derivatives package registration smoke test.

Suggested schedule:
1. Worker 0 (foundation): U1, package scaffolds, U2, contract test for download_table with scripted_server-style stub (note tests/helpers.py scripted_server is GET-only; CSV sources POST → use _StubClient recording fetch_bytes kwargs, per tests/unit/test_stock_day.py pattern).
2. Worker A (after U2): U4→U5→U6 then U9/U10/U11/U13/U16 (+ unit tests w/ tests/fixtures/taifex/*.csv cp950 fixtures).
3. Worker B (after U1): U3, U7 then U8/U12, then U14/U15/U17 (openapi trio can start even before U2/U3 land — only needs U1).
4. Final integration: bawan/derivatives/__init__.py register_tools wiring all 10 modules; registry smoke test (registered.tags == {"taifex"}); full `uv run pytest -m "not integration"` (addopts already enforces).

Test coverage targets per cluster: unit tests per source module (canned cp950 CSV fixtures, UpstreamFormatError match strings), contract tests per tool module (fake client, exact rendered output strings, empty-data messages: "查無股價指數類保證金資料" / "查無選擇權 Delta 資料"), all under tests/fixtures/taifex/ + tests/unit/ + tests/contract/ with the autouse block_network conftest guard.

---

# APPENDIX — Tool-side per-module inventory (orchestrator) + planned layout


## Reference tool modules (TWSEMCPServer/tools/taifex/, all: register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None))

tools/taifex/__init__.py = 1-line docstring only (no register_tools — bawan side adds delegation).

### daily_market_report.py (161 lines)
Imports: collections.defaultdict; utils(TWSEAPIClient, cap_rows, plain); toolkit(Limit, TradingDate, handle_api_errors); utils.taifex(fetch_period, is_stock_code, stock_futures_contracts); sources.taifex.daily_report(ALL_CONTRACTS, futures_quotes, has_regular_session, option_quotes).
Constants: MAX_SPAN_DAYS=31, MAX_OUTPUT_ROWS=300. Inner: _fetch(gateway, contract), _list_contracts(gateway, kind, start_date, end_date)->str.
Tools: get_daily_futures_market_report(contract: str = "TX", start_date: TradingDate = "", end_date: TradingDate = "") -> str [:45]; get_daily_options_market_report(contract: str = "TXO", start_date="", end_date="", ...) [:99].
Node: bawan.derivatives.daily-market-report (src :45-161).

### futures_position.py (62 lines)
Imports: sources.taifex.institutional(Positions, institutional_split); utils(TWSEAPIClient, cap_rows, plain); toolkit(TradingDate, handle_api_errors); utils.taifex(fetch_period).
Constants: MAX_SPAN_DAYS=92, MAX_OUTPUT_ROWS=300. Helper: _summary(p: Positions) -> str [:22].
Tool: get_futures_institutional(start_date: TradingDate = "", end_date: TradingDate = "") -> str [:35].
Node: bawan.derivatives.futures-position (src :35-62).

### institutional_details.py (150 lines)
Imports: collections.OrderedDict; sources.taifex.institutional(multi-line import); utils(TWSEAPIClient, cap_rows, plain); toolkit(TradingDate, handle_api_errors); utils.taifex(fetch_period, is_contract_code).
Constants: MAX_SPAN_DAYS=92, MAX_OUTPUT_ROWS=300. Helpers: format_trader_rows(rows: List[ContractPositions], value_unit: str, side_labels=("多","空")) -> List[str] [:30]; _query(gateway, contract, start_date, end_date) [:57]; _render(title, rows, label, value_unit, side_labels) [:79].
Tools: get_institutional_traders_by_futures(contract: str = "", start_date="", end_date="") [:88]; get_institutional_traders_by_options(contract="", start_date="", end_date="") [:108]; get_institutional_traders_calls_puts(contract="", call_put="", ...) [:128].
Node: bawan.derivatives.institutional-details (src :88-150).

### institutional_general.py (58 lines)
Imports: sources.taifex.institutional(institutional_totals); utils(TWSEAPIClient, cap_rows, plain); toolkit(TradingDate, handle_api_errors); utils.taifex(fetch_period).
Constants: MAX_SPAN_DAYS=92, MAX_OUTPUT_ROWS=300.
Tool: get_institutional_general(start_date: TradingDate = "", end_date: TradingDate = "") -> str [:27].
Node: bawan.derivatives.institutional-general (src :27-58).

### intraday.py (198 lines)
Imports: threading; collections.OrderedDict; sources.taifex.ticks(Trade, products, trades, trading_days); utils(TWSEAPIClient); toolkit(TradingDate, handle_api_errors); utils.deadline(time_budget); utils.taifex(is_stock_code, stock_futures_contracts).
Types: Interval = Literal[1, 5, 15, 30, 60] [:24]; Session = Literal["day", "night", "all"] [:25].
Constants: SESSIONS = {"day": "日盤", "night": "夜盤", "all": "夜盤＋日盤"} [:26]; MAX_BARS=300 [:29]; MAX_PARSED=16 [:30]; INTRADAY_BUDGET=120 [:33].
Helpers: session_of(hhmmss: int) -> str [:36]; _contracts(volume: float) -> str [:41]; build_bars(ticks: List[Trade], interval: int, start_minute: int, end_minute: int) -> List[dict] [:45]; summarize(ticks: List[Trade]) -> str [:71]; format_session(label, ticks, interval, start_minute, end_minute) -> List[str] [:89]; _ticks(day: str, contract: str) -> List[Trade] [:113].
Tool: get_futures_intraday(contract: str = "TX", date: TradingDate = "", interval: Interval = 5, session: Session = "day", ...) [:133].
Node: bawan.derivatives.intraday (src :36-198).

### large_traders_oi.py (119 lines)
Imports: sources.taifex.large_traders(LargeTraderPosition, futures_large_traders, option_large_traders); utils(TWSEAPIClient, cap_rows, plain); toolkit(TradingDate, handle_api_errors); utils.taifex(fetch_period).
Constants: MAX_SPAN_DAYS=31 [:22]; MAX_OUTPUT_ROWS=300 [:23]; _TYPE_LABELS = {"0": "所有交易人", "1": "特定法人"} [:25]; _SETTLE_LABELS = {"666666": "所有月份合計", "999912": "所有月份總計", "999999": "所有月份總計"} [:27].
Helpers: month_label(code: str) -> str [:30]; _positions(r: LargeTraderPosition) -> str [:35].
Tools: get_large_traders_futures_oi(contract: str = "TX", start_date="", end_date="") [:46]; get_large_traders_options_oi(contract: str = "TXO", call_put: str = "", ...) [:82].
Node: bawan.derivatives.large-traders-oi (src :46-119).

### margin.py (96 lines)
Imports: utils(TWSEAPIClient); toolkit(handle_api_errors); utils.taifex(TAIFEX_HEADERS).
URLs: _INDEX_MARGIN_URL = "https://openapi.taifex.com.tw/v1/IndexFuturesAndOptionsMargining" [:9]; _STOCK_MARGIN_URL = "https://openapi.taifex.com.tw/v1/SingleStockFuturesMargining" [:10].
Tools: get_index_futures_margin(contract: str = "") -> str [:18]; get_stock_futures_margin(stock_code: str = "") -> str [:57].
Node: bawan.derivatives.margin (src :18-96).

### options_analytics.py (109 lines)
Imports: utils(TWSEAPIClient); toolkit(handle_api_errors); utils.taifex(TAIFEX_HEADERS).
URLs: _DELTA_URL = "https://openapi.taifex.com.tw/v1/DailyOptionsDelta" [:9]; _OI_CHANGE_URL = "https://openapi.taifex.com.tw/v1/va01" [:10].
Tools: get_options_delta(...) [:18] (params per docstring: contract 預設 TXO, contract_month e.g. 202605/202605W1, call_put 買權/賣權); get_options_oi_change() -> str [:80].
Node: bawan.derivatives.options-analytics (src :18-109).

### put_call_ratio.py (60 lines)
Imports: datetime.timedelta; sources.taifex.put_call_ratio(put_call_ratios); utils(TWSEAPIClient, plain); toolkit(TradingDate, handle_api_errors); utils.taifex(parse_date_range, taipei_today).
Tool: get_put_call_ratio(start_date: TradingDate = "", end_date: TradingDate = "") -> str [:27].
Node: bawan.derivatives.put-call-ratio (src :27-60).

### trading_statistics.py (103 lines)
Imports: utils(TWSEAPIClient); toolkit(handle_api_errors); utils.taifex(TAIFEX_HEADERS).
URLs: _ANNUAL_URL = "https://openapi.taifex.com.tw/v1/AnnualTradingVolume" [:9]; Market = Literal["futures", "options"] [:11]; _MONTHLY_STATS_URLS = {...} [:12].
Tools: get_annual_trading_volume(contract: str = "") -> str [:23]; get_monthly_trading_statistics(market: Market = "futures") -> str [:62].
Node: bawan.derivatives.trading-statistics (src :23-103).

## Target-side facts (bawan-mcp, HEAD 3963768 clean; stock root NOT a git repo)

- platform/registry.py:56 SOURCE_TAGS already has "bawan.derivatives": frozenset({"taifex"}); :177-178 _INFRASTRUCTURE_PACKAGES = frozenset({"platform","sources","server","prompts","evals","_meta"}); discover_tool_modules() (:181) auto-discovers bawan/<domain>/ packages not in infra set → creating bawan/derivatives/ with register_tools auto-registers; NO skip-list edit needed.
- platform/api_client.py:329 fetch_json(self, url, params=None, timeout=APIConfig.DEFAULT_TIMEOUT, headers=None, json_body=None, cache_ttl=0) -> Any — full-URL JSON, docstring already names taifex.com.tw. :359 fetch_bytes(self, url, data=None, params=None, headers=None, timeout=APIConfig.DEFAULT_TIMEOUT, method="GET", cache_ttl=0, session=None) -> bytes — supports POST form + cache. Both cover TAIFEX needs; no platform client gap.
- platform/registry.py:122 class ToolRegistrar; :145 def tool(self, name_or_fn=None, **kwargs) — duck-typed @mcp.tool works.
- P2a ported module pattern (bawan/market_data/otc/index.py:12): keeps `def register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None)` VERBATIM with `from fastmcp import FastMCP`; `_client = client or TWSEAPIClient.get_instance()`; `@mcp.tool` + `@handle_api_errors()`.
- market_data/__init__.py: domain entry with register_tools(registrar, client=None) doing lazy `from . import <groups>` INSIDE the function + per-group delegation (template for derivatives/__init__.py + derivatives/taifex/__init__.py).
- Fidelity diff protocol verified: diff <(grep -v '^from ' ref) <(grep -v '^from ' ported) → empty (checked otc/index.py).
- GAP: tests/helpers.py:9 scripted_server(*responses) — each response = (status, body:bytes, content_type); implements ONLY do_GET → POST-form tests (download_table) need a do_POST addition (orchestrator-owned file; workers must not touch).
- tests/conftest.py:16 block_network autouse fixture; _ALLOWED_HOSTS={"127.0.0.1","localhost","::1"}; monkeypatches requests.Session.request.
- tests/fixtures/ dirs: cbc, mis, mops, ndc, sitca, tpex, twse — add tests/fixtures/taifex/.
- P2a plan (../../../docs/design/2026-12-12-bawan-p2a-marketdata-plan.md) structure to mirror: header (Plan/Spec authority/Implementation map/Oracle/Builds on) → Goal → Architecture → Scope decisions → Global Constraints → Review Focus → File Structure → Execution order & dependencies → Fidelity Trace Matrix → Gate → compact Task sections (Spec/Files/Interface/TDD/Scope) → self-review checklist.
- P2a contract (bawan/p2a-d-porting-contract.md) sections to adapt: Paths / Read-first / import-mapping table (imports EXCLUDED from fidelity diff) / Conventions / Fidelity requirement / Scope constraints (HARD) / TDD flow / Report format. P2b deltas: utils/taifex.py UN-deferred (in scope as sources/taifex/helpers.py); utils.institutional stays DEFERRED (P2c); mapping rows added for TAIFEX symbols; scope = derivatives tools only (sources are orchestrator foundation).

## Planned P2b layout (orchestrator decisions)

- bawan/sources/taifex/: __init__.py, helpers.py (← utils/taifex.py), download.py, daily_report.py, institutional.py, large_traders.py, put_call_ratio.py, ticks.py — FOUNDATION (orchestrator inline, Tasks A1/A2).
- bawan/derivatives/__init__.py (domain entry) + bawan/derivatives/taifex/{__init__.py + 10 tool modules} — tools layer (Tasks B1/B2 workers + wiring).
- Cluster A (worker): daily_market_report, futures_position, institutional_details, institutional_general, large_traders_oi. Cluster B (worker): intraday, put_call_ratio, margin, options_analytics, trading_statistics. Disjoint files; both depend only on client+sources layer.
- Package __init__ skeletons (lazy register_tools importing all 10 modules) created by orchestrator in foundation task so workers never touch shared files; wiring verification in final task via registry discovery.
- Task A1: helpers.py + download.py + scripted_server do_POST + unit tests (nodes taifex-client, taifex-download). Task A2: 5 source gateways + unit tests (nodes taifex-daily-report, taifex-institutional, taifex-large-traders, taifex-put-call-ratio, taifex-ticks). Task B1/B2: tool clusters + contract tests. Task C: wiring + full gate + fidelity trace + ledger.
