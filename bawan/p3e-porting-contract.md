# P3e porting contract — the 13 prompt-referenced tools

Rulings R1–R6 live in `p3e-impl-map.md`. This file is the operative rules table for the worker.
One task, one commit.

## §0 Fidelity rule

Spec-table entries and tool bodies are copied **byte-verbatim** from the reference line ranges
in §3 (digest-verified against the spec store). The ONLY permitted deviations are:
(a) the import adaptations in §1, (b) the new-list wrapper + comment in §2, (c) the R4 note
update in `exright_indices.py`. Existing code in the landing files is untouched (additions only,
except the R4 header note). Any other deviation = stop and report.

## §1 Import adaptations

TWSE reference imports (`utils`, `toolkit`, `utils.*`, `sources.*`) → bawan equivalents:

| reference import | bawan import | applies to |
|---|---|---|
| `from utils import TWSEAPIClient, ...` | already imported in each landing module (`from ...platform.api_client import TWSEAPIClient`) — no change | all |
| `from utils import format_list_response, printed, DEFAULT_DISPLAY_LIMIT, ...` | `from ...platform.formatters import format_list_response, printed` / `from ...platform.pagination import DEFAULT_DISPLAY_LIMIT` (match what the landing file already imports; add only what's missing) | #8, #13 |
| `from toolkit import Limit, Offset, TradingDate, handle_api_errors` | landing files already import these (`...platform.params`, `...platform.decorators`) — no change | #8, #13 |
| `from utils.institutional import SIDES, SORT_LABELS, Investor, Side, rank` | `from ...chips.ranking import SIDES, SORT_LABELS, Investor, Side, rank` (impl-map R3) | #13 |
| `from fastmcp.exceptions import ToolError` | unchanged | #13 |
| `from sources.tpex.insti_daily import tpex_flows` | `from ...sources.tpex.insti_daily import tpex_flows` | #13 |
| `from sources.twse.twtb4u import DayTradingTarget, day_trading` | `from ...sources.twse.twtb4u import DayTradingTarget, day_trading` | #8 |
| spec-table modules: `from toolkit import CompanyToolSpec, ListToolSpec, create_company_tool, create_list_tool` | `from ...platform.factory import CompanyToolSpec, ListToolSpec, create_company_tool, create_list_tool` (basic_info.py already imports MSG_NO_DATA from factory — extend that import) | #1–#7, #9–#12 |

Do not add imports that are already present in the landing file.

## §2 Comment rule (new spec lists only)

Each NEW spec list introduced by P3e gets one comment line directly above it:

```python
# P3e port: verbatim entries from <reference path>:<lines> (spec node <id>); impl-map R1 — gap list only.
```

For plain-def ports (#8, #13) no header comment is needed — the tool body itself is verbatim.
(The P3d §2 whole-file header rule does NOT apply: these are additive edits to existing P2 files,
not verbatim file ports.)

## §3 Tool table — source ranges and wiring

### market_data/company/basic_info.py (+3)

Add to imports: `CompanyToolSpec, ListToolSpec, create_company_tool, create_list_tool` (extend
the existing `...platform.factory` import) and `List` to the typing import.

Two new module-level lists, placed after the existing code (before `register_tools`):

1. `P3E_LIST_TOOLS: List[ListToolSpec]` with ONE verbatim entry — `get_market_disposal_stocks`
   from `TWSEMCPServer/tools/company/basic_info.py:50-56`
   (node `bawan.marketdata.market-disposal-stocks`).
2. `P3E_COMPANY_TOOLS: List[CompanyToolSpec]` with TWO verbatim entries —
   `get_company_profile` (`:103-104`, node `bawan.marketdata.company-profile`) and
   `get_company_eps_statistics` (`:107-108`, node `bawan.marketdata.company-eps-statistics`).

Inside `register_tools`, append the two loops (same shape as `market_data/company/listing.py:101-102`):

```python
    for spec in P3E_LIST_TOOLS:
        create_list_tool(mcp, spec, _client)
    for spec in P3E_COMPANY_TOOLS:
        create_company_tool(mcp, spec, _client)
```

### market_data/company/esg.py (+1)

`get_company_governance_info` — `CompanyToolSpec` verbatim from `tools/company/esg.py:10-11`
(node `bawan.marketdata.company-governance-info`). Same list+loop pattern as basic_info.py
(list name `P3E_COMPANY_TOOLS`, local to this module).

### market_data/company/financials.py (+3)

Three `CompanyToolSpec` entries verbatim from `tools/company/financials.py`:
`:42-43` get_company_quarterly_earnings_forecast_achievement (node
`bawan.marketdata.company-earnings-forecast-achievement`), `:44-45`
get_company_quarterly_audit_variance (node `bawan.marketdata.company-quarterly-audit-variance`),
`:46-47` get_company_profitability_analysis (node
`bawan.marketdata.company-profitability-analysis`). Same list+loop pattern.

### market_data/trading/market.py (+4)

Four `ListToolSpec` entries verbatim from `tools/trading/market.py`:
`:25-31` get_financial_program_abnormal_recommendations (node
`bawan.marketdata.financial-program-abnormal-recommendations`), `:32-38`
get_suspended_day_trading_announcement (node `bawan.marketdata.suspended-day-trading-announcement`),
`:66-72` get_margin_loan_restrictions_announcement (node
`bawan.marketdata.margin-loan-restrictions-announcement`), `:98-104`
get_securities_trading_changes (node `bawan.marketdata.securities-trading-changes`).
New list `P3E_LIST_TOOLS` + loop. NOTE: the reference `SIMPLE_LIST_TOOLS` contains many other
entries — copy ONLY these four (impl-map R1). Reference formatter lines use `i.get(...)` keys
exactly as in the source range.

### market_data/history/exright_indices.py (+1, R4)

`get_daily_day_trading_targets` verbatim from
`tools/history/exright_day_trading_indices.py:85-133` (node
`bawan.marketdata.exright-day-trading-indices`): a plain `@mcp.tool @handle_api_errors()` def
inside `register_tools`. Add import `from ...sources.twse.twtb4u import DayTradingTarget,
day_trading`. UPDATE the module docstring note at `:8` (deferred → ported in P3e). The
`_client` variable name in the bawan `register_tools` must match what the body uses — the
reference body uses `_client`; bawan's `register_tools` also binds `_client` (verify).

### market_data/otc/history.py (+1, R3)

`get_otc_institutional` verbatim from `tools/otc/history.py:57-108` (node
`bawan.marketdata.otc-history`): plain `@mcp.tool @handle_api_errors()` def inside
`register_tools`. Add at module top: the `OTC_SECTS` constant verbatim from `:22`. Imports per
§1 (`...chips.ranking`, `...sources.tpex.insti_daily`, `fastmcp.exceptions`). The body's
docstring references sibling tools by name — verbatim, no edits.

## §4 Server wiring

NONE. Every landing module's `register_tools` is already called by `register_all_tools`;
`build_server()` needs no change. After the port, prompt registration emits ZERO missing-tool
warnings (impl-map R5).

## §5 Test updates

1. Contract tests — follow each file's existing convention (some use an `EXPECTED_TOOLS` set,
   others assert per-tool): `test_company_basic_info.py` +3, `test_company_esg.py` +1,
   `test_company_financials.py` +3, `test_trading_market.py` +4, `test_otc_history.py` +1,
   `test_history_exright_indices.py` +1. Add at least one behavior test per NEW tool following
   the file's existing style (mock client + assert output shape) where the file has such tests;
   for spec-table tools the file convention may be registration-only — match it.
2. `tests/unit/test_prompt_tool_references_unit.py`: `KNOWN_GAP` → `frozenset()`; rewrite the
   comment block to state the gap was retired in P3e (keep the bidirectional assert as-is —
   it now proves zero missing).
3. Grep tests for a hard-coded `151` count (e.g. `test_server_skeleton.py`,
   `test_tool_registration.py`) — update to `164` if present.

## §6 Gates (worker runs, reports output tails)

```
cd /mnt/md0/raid0_home/sensei/works/stock/bawan-mcp
uv run pytest tests/contract/test_company_basic_info.py tests/contract/test_company_esg.py \
  tests/contract/test_company_financials.py tests/contract/test_trading_market.py \
  tests/contract/test_otc_history.py tests/contract/test_history_exright_indices.py \
  tests/unit/test_prompt_tool_references_unit.py tests/unit/test_prompt_registration_unit.py -q
uv run lint-imports
uv run pytest -q            # full suite: expect 2303-passed baseline + new tests, 0 failed
uv run python -c "from bawan.platform.server import build_server; import asyncio; \
mcp=build_server(); reg=None; \
print(len(asyncio.run(mcp.list_tools())))"   # expect 164
```

Plus a fidelity self-check: for each §3 range, `diff <(sed -n '<start>,<end>p' <reference>)`
against the copied lines — must be identical modulo §1/§2 adaptations. Report the diff command
outputs.

## §7 Trace

| spec node | reference range | landing |
|---|---|---|
| bawan.marketdata.company-profile | TWSEMCPServer/tools/company/basic_info.py:103-104 | market_data/company/basic_info.py |
| bawan.marketdata.company-eps-statistics | …/basic_info.py:107-108 | market_data/company/basic_info.py |
| bawan.marketdata.market-disposal-stocks | …/basic_info.py:50-56 | market_data/company/basic_info.py |
| bawan.marketdata.company-governance-info | TWSEMCPServer/tools/company/esg.py:10-11 | market_data/company/esg.py |
| bawan.marketdata.company-earnings-forecast-achievement | TWSEMCPServer/tools/company/financials.py:42-43 | market_data/company/financials.py |
| bawan.marketdata.company-quarterly-audit-variance | …/financials.py:44-45 | market_data/company/financials.py |
| bawan.marketdata.company-profitability-analysis | …/financials.py:46-47 | market_data/company/financials.py |
| bawan.marketdata.exright-day-trading-indices | TWSEMCPServer/tools/history/exright_day_trading_indices.py:85-133 | market_data/history/exright_indices.py |
| bawan.marketdata.financial-program-abnormal-recommendations | TWSEMCPServer/tools/trading/market.py:25-31 | market_data/trading/market.py |
| bawan.marketdata.suspended-day-trading-announcement | …/trading/market.py:32-38 | market_data/trading/market.py |
| bawan.marketdata.margin-loan-restrictions-announcement | …/trading/market.py:66-72 | market_data/trading/market.py |
| bawan.marketdata.securities-trading-changes | …/trading/market.py:98-104 | market_data/trading/market.py |
| bawan.marketdata.otc-history | TWSEMCPServer/tools/otc/history.py:57-108 | market_data/otc/history.py |
