# P2a Phase-D Tool-Group Porting Contract

You are porting ONE tool-group from the **TWSEMCPServer** reference codebase into the **bawan-mcp** project as a **faithful port**. Part of the P2a marketdata build (confirmed spec store `../../../.wagui/stores/bawan/`; design `../../../docs/design/2026-12-12-bawan-implementation-design.md`). The orchestrator dispatches one agent per independent tool-group; you own exactly one group.

## Paths (repo root = `/mnt/md0/raid0_home/sensei/works/stock`)
- Reference codebase: `TWSEMCPServer/` — your group's tools under `TWSEMCPServer/tools/<group>/`.
- Target project: `bawan-mcp/` (own git repo — run all bawan/pytest commands from here).
- Impl map: `bawan/p2a-impl-map.md` — has YOUR group's exact reference file paths + custom line ranges + spec-node mapping. Find your group's section.
- Plan: `../../../docs/design/2026-12-12-bawan-p2a-marketdata-plan.md` — your Task `<D#>` section.
- Spec nodes: `../../../.wagui/stores/bawan/specs/requirements/bawan.marketdata.*.md` — `ls` this dir, read your group's node files (EARS requirements).

## Read first (in order)
1. `bawan/p2a-impl-map.md` — your group's section (reference paths + ranges + spec nodes).
2. `../../../docs/design/2026-12-12-bawan-p2a-marketdata-plan.md` — your Task `<D#>` (spec nodes, files, interface, scope/deferrals).
3. `bawan-mcp/bawan/market_data/company/listing.py` + `bawan-mcp/bawan/market_data/company/__init__.py` + `bawan-mcp/tests/contract/test_company_listing.py` — the **D1 porting TEMPLATE** (faithful module + `register_tools` delegation + contract test).
4. The reference file(s) the map names for your group.
5. Your group's spec-node files.

## Import-mapping table (reference → bawan). Map EVERY reference import. Imports are EXCLUDED from the fidelity diff.
| Reference symbol(s) | bawan module |
|---|---|
| `TWSEAPIClient` | `...platform.api_client` |
| `printed, plain, truncate, cap_rows, format_multiple_records, format_list_response, format_properties_with_values_multiline, is_empty_or_na, has_meaningful_data, filter_meaningful_fields, format_meaningful_fields_only, create_simple_list_formatter` | `...platform.formatters` |
| `Page, Paged, DEFAULT_DISPLAY_LIMIT, MSG_NO_MATCHING_DATA, MSG_TOTAL_RECORDS, MSG_OFFSET_OUT_OF_RANGE` | `...platform.pagination` |
| `handle_api_errors` | `...platform.decorators` |
| `TradingDate, RequiredTradingDate, Limit, Offset, calendar_date, DATE_PATTERN` | `...platform.params` |
| `ListToolSpec, create_list_tool, create_company_tool, CompanyToolSpec` | `...platform.factory` |
| `float_or_none, decimal_or_none, int_or_none` | `...platform.parse` |
| `taipei_today, roc_date, roc_day, slash_date, parse_roc_date, roc_to_ad, ad_to_roc, roc_year_of` | `...platform.date_helper` |
| `to_roc_year` | `...sources.mops.client` |
| `available_months, query_rows` | `...sources.sitca.client` |
| `time_budget` | `...platform.deadline` |
| `InvalidArgument, UpstreamFormatError, DeadlineExceeded, UpstreamUnavailable` | `...platform.errors` |

- A reference `from utils import A, B, C` may **SPLIT** across bawan modules (e.g. `TWSEAPIClient`→api_client, `printed`→formatters, `Page`→pagination). Split it; each symbol from its table module. Relative depth from `bawan/market_data/<group>/<module>.py` is `...` (= `bawan`).
- Symbol NOT in the table? `grep -rn "def SYMBOL\|class SYMBOL\|^SYMBOL" bawan-mcp/bawan/` to locate it; map there. If NOT found AND not deferred below → **STOP + report as blocker** (do NOT stub or invent).
- **DEFERRED — do NOT port:** `utils.institutional` (Investor/Side/SIDES/SORT_LABELS/rank), `utils.taifex` (TAIFEX_HEADERS/fetch_period), and any tool importing them (these are P2b/P2c or deferred conflicts #2/#3). Skip those tools; list them in your report.
- Keep `from fastmcp import FastMCP`, `from fastmcp.exceptions import ToolError`, `from pydantic import Field`, `from typing import ...`, `import re`, `from decimal import Decimal`, etc. as in the reference.

## Conventions
- Each tool module keeps the reference's `register_tools(...)` signature **VERBATIM** (fidelity). At runtime it receives a bawan `ToolRegistrar` (duck-typed; the factory calls `mcp.tool(...)` / `mcp.tool(name=, description=)(fn)`).
- Your group's `bawan/market_data/<group>/__init__.py` exposes `register_tools(registrar, client=None)` that imports + delegates to your module(s) — template: `company/__init__.py`.
- Source clients exist under `bawan/sources/` (twse, tpex, mops, sitca, cbc, ndc, mis); services under `bawan/market_data/services/`. Import as needed.
- **Faithful port**: copy the reference module body, change ONLY import lines to bawan paths. Do not refactor, rename, or "improve" logic.

## Fidelity requirement (CRITICAL)
- Non-import content of each ported module must be **IDENTICAL** to the reference. Verify per module:
  `diff <(grep -v '^from ' TWSEMCPServer/<ref>) <(grep -v '^from ' bawan-mcp/bawan/market_data/<group>/<module>)` → must be empty. If a line MUST differ (a bawan path is absent), note it explicitly in your report.

## Scope constraints (HARD)
- Create ONLY: `bawan-mcp/bawan/market_data/<group>/*` (your modules + `__init__.py`), `bawan-mcp/tests/contract/test_<group>*.py`, and fixtures ONLY under `bawan-mcp/tests/fixtures/market_data/<group>/` if needed.
- Do NOT touch: `bawan-mcp/bawan/market_data/__init__.py` (orchestrator wires it), any other group's directory, `bawan/platform/*`, `bawan/sources/*`, `tests/helpers.py`, `tests/conftest.py`. If you need a change outside your scope → STOP + report it.
- Do NOT `git commit`. Leave files in the working tree; the orchestrator reviews + commits.
- Do NOT run the full gate (`tests/unit tests/contract`); run ONLY your group's tests. The orchestrator runs the full gate.
- Honor your group's deferrals (noted in plan/map). Do NOT port deferred tools; list them in your report.

## TDD flow
1. Write contract test(s): assert tool registration (names, count, tags, empty_data_type/schema) + unit-test bespoke logic against canned responses. Use `tests/helpers.py` `scripted_server` for canned HTTP (template: `tests/contract/test_company_listing.py`). Offline only — the autouse `block_network` fixture blocks real HTTP.
2. `uv run pytest tests/contract/test_<group>*.py -x -q` → confirm RED (ModuleNotFoundError / ImportError).
3. Implement the faithful port(s) + your group's `__init__.py`.
4. `uv run pytest tests/contract/test_<group>*.py -q` → confirm GREEN.
5. Run the fidelity diff (above) → empty, or note deviations.

## Report (return exactly this)
- Files created (paths).
- `uv run pytest tests/contract/test_<group>*.py -q` → N passed.
- Fidelity diff per module (empty / deviations noted).
- Spec nodes covered (`bawan.marketdata.*`) + deferred sub-parts skipped.
- Deviations from the reference / blockers (explicit). If you hit a missing symbol or an out-of-scope need, SAY SO — do NOT work around it.