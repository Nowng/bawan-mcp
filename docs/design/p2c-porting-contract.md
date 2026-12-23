# P2c Porting Contract — chips (籌碼面)

Companion to `bawan/p2c-impl-map.md` (scope, rulings R1–R9, task split, gate discipline).
Reference root: `TWSEMCPServer/` · Target root: `bawan-mcp/` (package `bawan/`) · venv/gate:
`cd bawan-mcp && uv run pytest tests/unit tests/contract` (baseline **896 passed**).

The contract is binding: every worker reads this before writing code. Fidelity = non-import diff of
port vs reference is EMPTY except adaptations listed here. Reference wins on any conflict.

---

## 1. Import adaptations (the ONLY allowed non-fidelity changes)

### Source modules (`bawan/sources/twse/*`, `bawan/sources/tdcc/*` — depth 3: pkg `bawan.sources.X`)

| Reference import | Target import |
|---|---|
| `from utils.api_client import TWSEAPIClient` | `from ...platform.api_client import TWSEAPIClient` |
| `from utils.errors import UpstreamFormatError` | `from ...platform.errors import UpstreamFormatError` |
| `from utils.parse import int_or_none` / `decimal_or_none` | `from ...platform.parse import ...` |
| `from utils.constants import SUMMARY_ROW_LABELS` | `from ..constants import SUMMARY_ROW_LABELS` (new `bawan/sources/constants.py`, ruling R3) |
| `from utils.date_helper import slash_date` | `from ...platform.date_helper import slash_date` |
| `from ..caching import day_cache_ttl` / `month_cache_ttl` | **unchanged** — `bawan/sources/caching.py` has both (`day_cache_ttl`:25, `month_cache_ttl`:14) |
| `from ..columns import column_index` / `qualified_fields` | **unchanged** — `bawan/sources/columns.py` (`qualified_fields`:8, `column_index`:32) |
| `from ..institutional import ...` (FlowDay, InstitutionalFlow, Trades, shares, InstitutionalAmount) | **unchanged** — `bawan/sources/institutional.py` already ported |
| `from .levels import LevelHolding` / `TOTAL` (tdcc) | **unchanged** — new `bawan/sources/tdcc/levels.py` (ruling R4) |

### Tool modules (`bawan/chips/*` — depth 2: pkg `bawan.chips`)

| Reference import | Target import |
|---|---|
| `from utils import TWSEAPIClient, DEFAULT_DISPLAY_LIMIT, Page, printed, format_list_response, cap_rows, plain` | `from ..platform.api_client import TWSEAPIClient` · `from ..platform.pagination import DEFAULT_DISPLAY_LIMIT, Page` · `from ..platform.formatters import printed, format_list_response, cap_rows, plain` (only the names each file uses) |
| `from toolkit import Limit, Offset, TradingDate, RequiredTradingDate, handle_api_errors` | `from ..platform.params import Limit, Offset, TradingDate, RequiredTradingDate` + `from ..platform.decorators import handle_api_errors` |
| `from utils.institutional import ...` (rank, yi, week_start, Literals, SORT_LABELS, SIDES, PERIODS) | `from .ranking import ...` (ruling R2 — same package) |
| `from utils.mops import to_roc_year` | `from ..sources.mops.client import to_roc_year` (`:47`) |
| `from utils.deadline import time_budget` | `from ..platform.deadline import time_budget` |
| `from sources.institutional import Trades` | `from ..sources.institutional import Trades` |
| `from fastmcp.exceptions import ToolError` | **unchanged** (target precedent: `platform/decorators.py:12`) |
| `import requests` (qry_stock) | **unchanged** — external dep, target already allows it |

Precedent files to copy patterns from: `bawan/derivatives/taifex/put_call_ratio.py` (tool module shape),
`bawan/sources/tpex/{insti_daily,insti_summary,margin_balance,qfii}.py` (source import adaptations —
already-ported chips siblings).

## 2. Wiring (ruling R7)

`bawan/chips/__init__.py` — explicit wiring, shape of `bawan/derivatives/taifex/__init__.py`:
docstring (domain + 9 modules + ported-from note) → `TYPE_CHECKING` imports → `register_tools(
registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None` that imports all 9
modules and calls each `register_tools(registrar, client)`. Tool modules themselves keep the reference
signature `register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None)` with
`_client = client or TWSEAPIClient.get_instance()` and nested `@mcp.tool` + `@handle_api_errors()`
(`use_code_param=True` exactly where the reference has it: `get_company_board_shareholdings`,
`get_company_insider_holding_changes`, `get_shareholding_distribution`).

Discovery: `platform/registry.py` scans top-level `bawan/` dirs, skips `_INFRASTRUCTURE_PACKAGES`
(platform, sources, server, prompts, evals, _meta) → `bawan.chips` auto-discovered; `SOURCE_TAGS`
entry exists (`:57`), extended by Task C (R5). Workers never edit registry or other packages' wiring.

## 3. Fidelity requirements (all modules)

1. **Non-import diff EMPTY** vs reference (recipe: `diff <(grep -vE '^(import|from) ' ref) <(grep -vE '^(import|from) ' port)`), except: import lines (§1), the `ranking.py` rename note in the module
   docstring, and `chips/__init__.py` wiring (new glue, no reference counterpart — reference
   `tools/*/__init__.py` are docstring-only/dynamic).
2. Function names, signatures, defaults, decorators, docstrings (incl. Chinese user-facing text),
   error-message strings, rendered output format strings: **verbatim**.
3. Dataclasses/NamedTuples: same field names, order, types, `frozen=True` where reference is frozen.
4. Module constants: same names + values (URLs, TTLs, field tuples, Literals, level labels).
5. Era quirks and edge paths are behavior — port exactly (list per module in impl-map Task sections;
   e.g. t86 layout detection order, twt93u `old_layout`, twtb4u whitespace-normalizing `_fields`,
   TDCC token one-shot + 差異數調整/查無此資料 skips, mi_margn detail-missing error).
6. No new dependencies, no "improvements", no refactors, no deferrals. If the reference does something
   odd, the port does it too (odd ≠ wrong).

## 4. Test conventions

- **Unit tests** (source modules): `tests/unit/test_chip_twse_<name>.py` (A1 ×8),
  `tests/unit/test_chip_tdcc_<name>.py` (A2), `tests/unit/test_chip_ranking.py` (A2).
  TDD: tests first → RED (`ModuleNotFoundError`) → port → GREEN.
- Fixtures: `tests/helpers.py` `scripted_server` (`do_GET`:38, `do_POST` added in P2b — records
  request path/body/headers) for TWSE JSON envelope `{"stat": "OK", "fields": [...], "data": [...]}`
  (or `"tables"` for mi_margn/twtb4u); canned payloads mirror real published shapes (copy column
  names from the reference module docstrings). TDCC `qry_stock`: HTML fixtures (form page with
  SYNCHRONIZER_TOKEN + week select + result table; 差異數調整/查無此資料 variants) + stub session
  object (GET/POST sequence). `opendata`: small UTF-8-BOM CSV bytes fixture.
- **Contract tests** (tool modules): `tests/contract/test_chip_*.py` — stub `TWSEAPIClient`
  (record calls, return canned payloads), assert: tool registered under exact name, parameter
  schema/defaults, rendered output (exact strings for representative payloads), ToolError messages,
  local filters (institutional "stock" drops 00-prefix; block-trades local-only), pagination
  (Limit/Offset), TDCC cache/eviction + weeks bound (`Field(ge=1, le=13)`), ranking order (B1
  institutional/amounts).
- Literal-sync (R2): extend literal coverage so `Investor`/`Side`/`Period` (ranking.py) match their
  mapping keys — target has `tests/unit/test_params.py`; follow its style.
- **Reference wins**: when a test and the reference disagree, fix the test (P2b lesson: slash dates
  `YYYY/MM/DD` render as dashes in display layer — verify formats with byte/codepoint scans, never
  by eye; never weaken an assertion to make it pass).

## 5. Process rules (hard)

- **Never call `compress` / `decompress` / `search_context`** in a worker session.
- **Incremental writes**: create each target file right after reading its reference counterpart;
  never batch-read-then-batch-write.
- Read reference file IN FULL (it is ≤ 190 lines each) before writing the port.
- Disjoint files only (impl-map task sections); no commits (orchestrator commits); no edits outside
  the task's file list.
- Spec conflict (reference behavior vs a confirmed node's cited lines) → STOP that module, finish the
  rest, report the conflict — do not work around, do not edit specs.
- Gate before reporting: targeted tests green + full `uv run pytest tests/unit tests/contract`;
  report exact counts + any expected-red (A2 skeleton only).
- Report format: files written · RED→GREEN per file · targeted/full gate numbers · self-diff results ·
  deviations (must be none beyond §1–§3) · flags.

## 6. Node → module trace (workers cite this in reports)

| Spec node | Reference | Target | Task |
|---|---|---|---|
| bawan.chips.bfi82u | sources/twse/bfi82u.py:54-79 | sources/twse/bfi82u.py | A1 |
| bawan.chips.bfiauu | sources/twse/bfiauu.py:52-82 | sources/twse/bfiauu.py | A1 |
| bawan.chips.mi-margn | sources/twse/mi_margn.py:91-140 | sources/twse/mi_margn.py | A1 |
| bawan.chips.mi-qfiis | sources/twse/mi_qfiis.py:60-94 | sources/twse/mi_qfiis.py | A1 |
| bawan.chips.t86 | sources/twse/t86.py:42-57 | sources/twse/t86.py | A1 |
| bawan.chips.twt93u | sources/twse/twt93u.py:88-124 | sources/twse/twt93u.py | A1 |
| bawan.chips.twtasu | sources/twse/twtasu.py:49-79 | sources/twse/twtasu.py | A1 |
| bawan.chips.twtb4u | sources/twse/twtb4u.py:81-127 | sources/twse/twtb4u.py | A1 |
| bawan.chips.tdcc-opendata | sources/tdcc/opendata.py:40-69 | sources/tdcc/opendata.py | A2 |
| bawan.chips.tdcc-qry-stock | sources/tdcc/qry_stock.py:103-120 | sources/tdcc/qry_stock.py | A2 |
| bawan.chips.institutional-utils | utils/institutional.py:24-33 | chips/ranking.py | A2 |
| bawan.chips.block-trades-detail | tools/history/block_trades_detail.py:21-74 | chips/block_trades_detail.py | B1 |
| bawan.chips.foreign-holdings-history | tools/history/foreign_holdings_history.py:26-71 | chips/foreign_holdings_history.py | B1 |
| bawan.chips.institutional | tools/history/institutional.py:43-151 | chips/institutional.py | B1 |
| bawan.chips.institutional-amounts | tools/history/institutional_amounts.py:28-70 | chips/institutional_amounts.py | B1 |
| bawan.chips.margin-balance | tools/history/margin_balance.py:25-96 | chips/margin_balance.py | B1 |
| bawan.chips.short-sale-lending | tools/history/short_sale_lending.py:27-144 | chips/short_sale_lending.py | B1 |
| bawan.chips.mops-insiders-tools | tools/mops/insiders.py:33-120 | chips/insiders.py | B2 |
| bawan.chips.otc-institutional-summary | tools/otc/institutional_summary.py:29-52 | chips/otc_institutional_summary.py | B2 |
| bawan.chips.shareholding-distribution | tools/tdcc/shareholding_distribution.py:165-180 | chips/shareholding_distribution.py | B2 |
| bawan.chips.institutional-client | sources/institutional.py:65-70 | (exists) sources/institutional.py | C verify |
| bawan.chips.tpex-insti-daily | sources/tpex/insti_daily.py:29-46 | (exists) sources/tpex/insti_daily.py | C verify |
| bawan.chips.tpex-insti-summary | sources/tpex/insti_summary.py:46-74 | (exists) sources/tpex/insti_summary.py | C verify |
| bawan.chips.tpex-margin-balance | sources/tpex/margin_balance.py:83-117 | (exists) sources/tpex/margin_balance.py | C verify |
| bawan.chips.tpex-qfii | sources/tpex/qfii.py:58-91 | (exists) sources/tpex/qfii.py | C verify |
| bawan.chips.mops-insiders | sources/mops/insiders.py:78-137 | (exists) sources/mops/insiders.py | C verify |