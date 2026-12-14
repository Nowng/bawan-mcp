# P3e impl-map — the 13 prompt-referenced tools (P2 coverage gap fill)

Companion to `p3e-porting-contract.md` (§1 import table, §2 comment rule, §3 tool table,
§4 wiring, §5 tests, §6 trace). This closes the follow-up recorded at the P3d ledger close
(「port 13 TWSE tools missing from prompts' reference set」). User authorization (2026-12-14):
「先補 13 個工具再接 P4」.

Spec nodes: 11 created + confirmed for this phase (store 235 nodes), plus 2 pre-existing
confirmed nodes that already covered the unported tools: `bawan.marketdata.exright-day-trading-indices`
(#8) and `bawan.marketdata.otc-history` (#13).

## Rulings

### R1 — Scope: exactly the 13 named tools, nothing else

Port **only** the 13 tools listed in §3. The TWSE reference modules carry MORE spec-table
entries than the gap list (e.g. `SIMPLE_BASIC_INFO_TOOLS` has 13 CompanyToolSpecs but only
2 are in the gap; `SIMPLE_LIST_TOOLS` in `tools/trading/market.py` and
`tools/company/basic_info.py` carry many non-gap entries). Copy **only the named entries** into
new, P3e-specific spec lists — do NOT wholesale-copy the TWSE tables (that would pull
out-of-scope tools in and break contract tests).

### R2 — Spec-table entries are byte-verbatim; new list + loop follow the listing.py precedent

Each `CompanyToolSpec` / `ListToolSpec` entry is copied byte-verbatim from the reference
(§3 line ranges, digest-verified against the spec nodes). Wiring precedent:
`bawan-mcp/bawan/market_data/company/listing.py:65` (`LISTING_TOOLS: List[ListToolSpec] = [...]`)
and `:101-102` (`for spec in LISTING_TOOLS: create_list_tool(mcp, spec, client)` inside
`register_tools`). Bawan's factory (`bawan/platform/factory.py`) is API-compatible with the
TWSE `toolkit` re-exports: `CompanyToolSpec(endpoint, name, description)` 3-arg form works
(`empty_data_type` defaults to "資料").

### R3 — #13 `get_otc_institutional`: cross-package import from `bawan.chips.ranking` is allowed

Landing: `bawan-mcp/bawan/market_data/otc/history.py` (inside `register_tools`). Imports:
`ToolError` ← `fastmcp.exceptions`; `SIDES, SORT_LABELS, Investor, Side, rank` ←
`bawan.chips.ranking` (:17-27, verified present); `tpex_flows` ← `bawan.sources.tpex.insti_daily`
(:29, verified present). The module constant `OTC_SECTS = {"": "EW", "stock": "EW", "etf": "EE",
"all": "AL"}` is defined verbatim from `TWSEMCPServer/tools/otc/history.py:22` at the top of the
bawan module. Cross-package import market_data→chips: no lint-imports contract forbids it
(the 8 kept contracts are package-layer based); if `lint-imports` flags it anyway, STOP and
report — do not restructure.

### R4 — #8 `get_daily_day_trading_targets`: un-defer the P2a note, land in exright_indices.py

Landing: `bawan-mcp/bawan/market_data/history/exright_indices.py`. The module header note at
`:8` ("the 當日沖銷交易 sub-tool (get_daily_day_trading_targets, TWTB4U) remains deferred")
must be UPDATED in the same commit (note → ported in P3e per node
`bawan.marketdata.exright-day-trading-indices`). Imports `DayTradingTarget, day_trading` ←
`bawan.sources.twse.twtb4u` (:52, :81 — verified present). The tool body is a plain
`@mcp.tool @handle_api_errors()` def (not a spec table) — verbatim from
`TWSEMCPServer/tools/history/exright_day_trading_indices.py:85-133`.

### R5 — Test updates: extend EXPECTED_TOOLS, retire KNOWN_GAP to the empty set

- Contract tests (extend to each file's existing convention; only 3 files currently carry
  `EXPECTED_TOOLS`, the rest assert per-tool — follow what's there):
  `test_company_basic_info.py` +3, `test_company_esg.py` +1, `test_company_financials.py` +3,
  `test_trading_market.py` +4, `test_otc_history.py` +1, `test_history_exright_indices.py` +1.
- `tests/unit/test_prompt_tool_references_unit.py`: `KNOWN_GAP` → `frozenset()` (keep the
  comment block, rewritten: gap retired in P3e; the bidirectional assert now proves ZERO
  missing names). The keyword-argument test (`test_every_keyword_argument_in_prompts_exists_on_the_tool`)
  starts checking all 13 tools' signatures — they are verbatim TWSE ports and the prompt text
  is verbatim TWSE, so it must pass; if it doesn't, STOP and report the mismatch.
- Grep for a hard-coded `151` tool count in `tests/contract/test_server_skeleton.py` /
  `test_tool_registration.py` and update if present. Server probe expectation: **151 → 164 tools**.
- After the port, `build_server()` emits ZERO "prompt references tool(s) not registered yet"
  warnings (P3d saw 8 warning lines; taifex module was already silent).

### R6 — One worker task, one commit

All 13 tools in a single commit (`P3e: port 13 prompt-referenced tools — close P2 coverage gap`).
No `__init__.py` lazy-wiring changes needed: every landing module is ALREADY wired into
`register_all_tools` (their existing `register_tools` is called; we only add tools inside).

## Tool table (summary — full detail in contract §3/§6)

| # | tool | TWSE source | spec node | bawan landing |
|---|------|-------------|-----------|---------------|
| 1 | get_company_profile | tools/company/basic_info.py:103-104 | bawan.marketdata.company-profile | market_data/company/basic_info.py |
| 2 | get_company_eps_statistics | tools/company/basic_info.py:107-108 | bawan.marketdata.company-eps-statistics | market_data/company/basic_info.py |
| 3 | get_market_disposal_stocks | tools/company/basic_info.py:50-56 | bawan.marketdata.market-disposal-stocks | market_data/company/basic_info.py |
| 4 | get_company_governance_info | tools/company/esg.py:10-11 | bawan.marketdata.company-governance-info | market_data/company/esg.py |
| 5 | get_company_profitability_analysis | tools/company/financials.py:46-47 | bawan.marketdata.company-profitability-analysis | market_data/company/financials.py |
| 6 | get_company_quarterly_audit_variance | tools/company/financials.py:44-45 | bawan.marketdata.company-quarterly-audit-variance | market_data/company/financials.py |
| 7 | get_company_quarterly_earnings_forecast_achievement | tools/company/financials.py:42-43 | bawan.marketdata.company-earnings-forecast-achievement | market_data/company/financials.py |
| 8 | get_daily_day_trading_targets | tools/history/exright_day_trading_indices.py:85-133 | bawan.marketdata.exright-day-trading-indices (pre-existing) | market_data/history/exright_indices.py (R4) |
| 9 | get_financial_program_abnormal_recommendations | tools/trading/market.py:25-31 | bawan.marketdata.financial-program-abnormal-recommendations | market_data/trading/market.py |
| 10 | get_suspended_day_trading_announcement | tools/trading/market.py:32-38 | bawan.marketdata.suspended-day-trading-announcement | market_data/trading/market.py |
| 11 | get_margin_loan_restrictions_announcement | tools/trading/market.py:66-72 | bawan.marketdata.margin-loan-restrictions-announcement | market_data/trading/market.py |
| 12 | get_securities_trading_changes | tools/trading/market.py:98-104 | bawan.marketdata.securities-trading-changes | market_data/trading/market.py |
| 13 | get_otc_institutional | tools/otc/history.py:57-108 | bawan.marketdata.otc-history (pre-existing) | market_data/otc/history.py (R3) |

Note: node ids are shorter than the registered tool names for #7 (`company-earnings-forecast-
achievement` node ↔ `get_company_quarterly_earnings_forecast_achievement` tool) — the
prompt-referenced / TWSE-source name is authoritative for registration; ids are labels only.
