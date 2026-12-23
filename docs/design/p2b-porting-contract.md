# P2b TAIFEX Tool-Cluster Porting Contract

You are porting ONE tool cluster (5 modules) of the **TAIFEX derivatives** domain from the **TWSEMCPServer** reference codebase into the **bawan-mcp** project as a **faithful port**. The orchestrator dispatches two agents in parallel (Cluster A / Cluster B); you own exactly your 5 tool modules. The sources layer (`bawan/sources/taifex/`) and both package `__init__.py` skeletons are ALREADY BUILT (foundation) — you consume them, never modify them.

## Paths (repo root = `/mnt/md0/raid0_home/sensei/works/stock`)
- Reference codebase: `TWSEMCPServer/` — your cluster's tools under `TWSEMCPServer/tools/taifex/` (READ-ONLY ground truth).
- Target project: `bawan-mcp/` (own git repo — run all bawan/pytest commands from here; tests via `uv run pytest`).
- Impl map: `bawan/p2b-impl-map.md` — APPENDIX has YOUR modules' exact imports, constants, helper signatures, tool names + reference line ranges. Find your cluster's section.
- Plan: `../../../docs/design/2026-12-13-bawan-p2b-derivatives-plan.md` — your Task **B1** (Cluster A) or **B2** (Cluster B) section + Review Focus table.
- Spec nodes: `../../../.wagui/stores/bawan/specs/requirements/bawan.derivatives.*.md` — read your 5 node files (EARS requirements).
- Foundation (read-only for you): `bawan-mcp/bawan/sources/taifex/` (helpers.py, download.py, daily_report.py, institutional.py, large_traders.py, put_call_ratio.py, ticks.py) and the skeletons `bawan-mcp/bawan/derivatives/__init__.py` + `bawan-mcp/bawan/derivatives/taifex/__init__.py`.

## Read first (in order)
1. `bawan/p2b-impl-map.md` — APPENDIX section for YOUR 5 modules.
2. `../../../docs/design/2026-12-13-bawan-p2b-derivatives-plan.md` — your Task B1/B2 + Global Constraints + Review Focus.
3. `bawan-mcp/bawan/market_data/otc/index.py` + `bawan-mcp/tests/contract/test_otc_index.py` — the **porting TEMPLATE** (faithful module + `register_tools` + contract-test registration pattern).
4. `bawan-mcp/bawan/sources/taifex/helpers.py` + your cluster's source modules — the APIs you import.
5. The reference file(s) the impl-map names for your modules.
6. Your 5 spec-node files.

## Import-mapping table (reference → bawan). Map EVERY reference import. Imports are EXCLUDED from the fidelity diff.
| Reference symbol(s) | bawan module |
|---|---|
| `TWSEAPIClient` | `...platform.api_client` |
| `printed, plain, truncate, cap_rows, format_multiple_records, format_list_response, format_properties_with_values_multiline, is_empty_or_na, has_meaningful_data, filter_meaningful_fields, format_meaningful_fields_only, create_simple_list_formatter` | `...platform.formatters` |
| `Page, Paged, DEFAULT_DISPLAY_LIMIT, MSG_NO_MATCHING_DATA, MSG_TOTAL_RECORDS, MSG_OFFSET_OUT_OF_RANGE` | `...platform.pagination` |
| `handle_api_errors` | `...platform.decorators` |
| `TradingDate, RequiredTradingDate, Limit, Offset, calendar_date, DATE_PATTERN` | `...platform.params` |
| `time_budget` | `...platform.deadline` |
| `InvalidArgument, UpstreamFormatError, DeadlineExceeded, UpstreamUnavailable` | `...platform.errors` |
| `TAIFEX_HEADERS, TAIFEX_DOWNLOAD_BASE, TAIFEX_CACHE_TTL, LATEST_LOOKBACK_DAYS, LATEST_LOOKUP_BUDGET, ParsedCsv, parse_yyyymmdd, parse_date_range, decode_and_parse_csv, fetch_period, download_form, is_contract_code, is_stock_code, stock_futures_contracts, SSF_LISTS_URL, SSF_LISTS_CACHE_TTL, taipei_today` | `...sources.taifex.helpers` (taipei_today is re-exported there with `# noqa: F401`, mirroring the reference — `from ...sources.taifex.helpers import taipei_today` resolves) |
| `download_table, trade_date, number, count` | `...sources.taifex.download` |
| `sources.taifex.daily_report` symbols (`ALL_CONTRACTS`, `futures_quotes`, `option_quotes`, `has_regular_session`, quote dataclasses) | `...sources.taifex.daily_report` (same module name) |
| `sources.taifex.institutional` symbols (`Positions`, `ContractPositions`, `institutional_totals`, `institutional_split`, `futures_contract_positions`, `option_contract_positions`, `calls_puts_positions`) | `...sources.taifex.institutional` (same module name) |
| `sources.taifex.large_traders` symbols (`LargeTraderPosition`, `futures_large_traders`, `option_large_traders`) | `...sources.taifex.large_traders` (same module name) |
| `sources.taifex.put_call_ratio` symbols (`PutCallRatioDay`, `put_call_ratios`) | `...sources.taifex.put_call_ratio` (same module name) |
| `sources.taifex.ticks` symbols (`Trade`, `trading_days`, `trades`, `products`) | `...sources.taifex.ticks` (same module name) |

- A reference `from utils import A, B` or `from toolkit import C` may **SPLIT** across bawan modules (e.g. `toolkit` → params + decorators). Split it; each symbol from its table module. Relative depth from `bawan/derivatives/taifex/<module>.py` is `...` (= `bawan`).
- Symbol NOT in the table? `grep -rn "def SYMBOL\|class SYMBOL\|^SYMBOL" bawan-mcp/bawan/` to locate it; map there. If NOT found → **STOP + report as blocker** (do NOT stub or invent).
- **DEFERRED — do NOT import:** reference `utils.institutional` (Investor/Side/SIDES/SORT_LABELS/rank — P2c). Note this is DISTINCT from the TAIFEX source module `bawan/sources/taifex/institutional.py`, which IS in scope and already ported.
- Keep `from fastmcp import FastMCP`, `from fastmcp.exceptions import ToolError`, `from typing import ...`, `import threading`, `from collections import OrderedDict`, etc. as in the reference.

## Conventions
- Each tool module keeps the reference's `def register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:` signature **VERBATIM** (+ `_client = client or TWSEAPIClient.get_instance()`, `@mcp.tool`, `@handle_api_errors()`). At runtime it receives a bawan `ToolRegistrar` (duck-typed).
- Do NOT create or edit ANY `__init__.py` — the skeletons exist (orchestrator-owned) and wire all 10 modules. Your contract tests import your module directly: `from bawan.derivatives.taifex.<module> import register_tools`.
- **Faithful port**: copy the reference module body, change ONLY import lines to bawan paths. Do not refactor, rename, or "improve" logic. Keep module-level constants (`MAX_SPAN_DAYS`, `_TYPE_LABELS`, `_SETTLE_LABELS`, `SESSIONS`, `Interval`/`Session`/`Market` Literals, openapi URLs) byte-identical.

## Fidelity requirement (CRITICAL)
- Non-import content of each ported module must be **IDENTICAL** to the reference. Verify per module:
  `diff <(grep -v '^from ' TWSEMCPServer/tools/taifex/<module>) <(grep -v '^from ' bawan-mcp/bawan/derivatives/taifex/<module>)` → must be empty. If a line MUST differ (a bawan path is absent), note it explicitly in your report.

## Scope constraints (HARD)
- Create ONLY: your 5 modules `bawan-mcp/bawan/derivatives/taifex/<your modules>.py` + `bawan-mcp/tests/contract/test_taifex_<module>.py` (5) + fixtures under `bawan-mcp/tests/fixtures/taifex/` with **module-prefixed filenames** (e.g. `intraday_*.csv`) to avoid collisions with the other cluster.
- Do NOT touch: `bawan/derivatives/__init__.py`, `bawan/derivatives/taifex/__init__.py`, the other cluster's 5 modules, `bawan/sources/**`, `bawan/platform/**`, `bawan/market_data/**`, `tests/helpers.py`, `tests/conftest.py`, the reference tree. If you need a change outside your scope → STOP + report it.
- Do NOT `git commit`. Leave files in the working tree; the orchestrator reviews + commits.
- Do NOT run the full gate; run ONLY your own contract tests. The orchestrator runs the full gate.
- **Never stub a missing symbol** — STOP + report.

## TDD flow
1. Write contract test(s) per module. Registration pattern (template `tests/contract/test_otc_index.py`): `mcp = FastMCP("t"); registered = RegisteredTools(); registrar = ToolRegistrar(mcp, tags=frozenset({"taifex"}), registered=registered); <module>.register_tools(registrar, client=<fake>)`; tool access `_fn(mcp, name) = asyncio.run(mcp.get_tool(name)).fn`. Assert: registered tool names/count/tags; recorded request URLs/params/headers; exact rendered strings; error paths (span limits, empty-data "查無…" messages). Use `_StubClient`/`_FakeClient` recording `fetch_json`/`fetch_bytes` kwargs (pattern: `tests/unit/test_stock_day.py`) or `scripted_server` for loopback HTTP (GET-only — POST-form paths are foundation-tested, not yours). Offline only — autouse `block_network` stays armed.
2. `uv run pytest tests/contract/test_taifex_<your modules>.py -x -q` → confirm RED (ImportError/AttributeError).
3. Implement the faithful ports (import lines remapped per table).
4. `uv run pytest tests/contract/test_taifex_<your modules>.py -q` → confirm GREEN.
5. Run the fidelity diff (above) per module → empty, or note deviations.

## Report (return exactly this)
- Files created (paths).
- `uv run pytest tests/contract/test_taifex_<your modules>.py -q` → N passed.
- Fidelity diff per module (empty / deviations noted).
- Spec nodes covered (`bawan.derivatives.*`) — all 5.
- Deviations from the reference / blockers (explicit). If you hit a missing symbol or an out-of-scope need, SAY SO — do NOT work around it.