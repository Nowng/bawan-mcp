# Closeout follow-up — K-section porting contract (15 TWSE openapi list tools)

Operational contract for the **C** workstream. Rulings/rationale/anchors live in
`bawan/followup-ksection-impl-map.md` (read it first, in full). Design:
`bawan/2026-12-15-bawan-integration-ksection-design.md` §2 (approved m10857/m10874).

Reference tree (READ-ONLY oracle — never edit): `/mnt/md0/raid0_home/sensei/works/stock/TWSEMCPServer/`
- Group A entries: `TWSEMCPServer/tools/trading/market.py`
- Group B entries + formatters: `TWSEMCPServer/tools/company/basic_info.py`

Landing tree (this repo): `bawan/market_data/trading/market.py`, `bawan/market_data/company/basic_info.py`.

---

## §0 Fidelity rules (binding — these are the failure modes that bite)

**Verbatim class (the 15 `ListToolSpec` entries + 3 formatters + `_COMPANY_NAME_HINT`):**
byte-verbatim copy from the reference. The ONLY permitted differences are (a) import lines — see
§1, (b) the mandated header comment in §2. **No** rewording of `summary`/`label`/`empty_data_type`/
`name_hint`, **no** reformatting of the `formatter` lambda, **no** reordering of fields, **no**
"improvements". If you think an entry is wrong, STOP and report — do not fix it inline.

Fidelity self-check (run per entry, paste EVERY output in the report — impl-map worker rule 3):
```
diff <(sed -n '<refStart>,<refEnd>p' TWSEMCPServer/tools/trading/market.py) \
     <(sed -n '<landStart>,<landEnd>p' bawan/market_data/trading/market.py)
```
must be EMPTY (or show only the §2 header line). Same for the 3 formatters + hint against
`basic_info.py`. A non-empty diff = you drifted; re-copy.

**Authored class (containers, wiring, tests):** follow §4/§5/§7 exactly.

## §1 Import adaptations

**None expected.** Both landing files already import everything the ported code needs:
- `market.py`: `ListToolSpec`, `create_list_tool`, `MSG_NO_DATA` (from `...platform.factory`),
  `format_list_response` (formatters), `DEFAULT_DISPLAY_LIMIT`/`MSG_NO_MATCHING_DATA`/`Page`
  (pagination), `Limit`/`Offset` (params), `handle_api_errors` (decorators).
- `basic_info.py`: same factory imports **plus** `truncate` (from `...platform.formatters`) — needed
  by `_fmt_ownership_change`/`_fmt_proposal_exercise`. Verified present.

Before wiring, confirm `from typing import List` exists in each landing file (the new
`EXTRA_LIST_TOOLS: List[ListToolSpec]` annotation needs it). If missing, add it and note as a
deviation. Do NOT add any other import. If a Group-B formatter references a name not already
imported, STOP and report (do not invent an import).

## §2 Mandated header comment

Place this comment immediately above each new `EXTRA_LIST_TOOLS` list (no per-entry comments —
entries stay verbatim):
```python
# K-section follow-up (closeout C): TWSE OpenAPI list tools ported verbatim from
# TWSEMCPServer/tools/<trading/market|company/basic_info>.py.
# Design: bawan/2026-12-15-bawan-integration-ksection-design.md §2. Do not reformat.
```

## §3 Spec nodes (15) — authored in KF-C1, BEFORE any code

One `requirement` node per tool. Ids are fixed (impl-map node map). Source citation: the entry's
full `ListToolSpec(` … `),` range in the reference file (endpoint anchor line in the impl-map; the
author opens the file, finds the `name="<tool>"` entry, and records its exact start/end line).
Digest: compute `sha256` over the cited range **using the same method the existing
`bawan.marketdata.*` nodes use** (inspect one — e.g. `bawan.marketdata.suspended-day-trading-
announcement` — and match it byte-for-byte in method). `certainty: static`.

Frontmatter (copy the template exactly, change id/title/sources/review):
```yaml
---
id: bawan.marketdata.<kebab>
type: requirement
ears: event
status: draft
nature: business
origin: explicit
confidence: 0.85
title: "<short title>"
sources:
  - path: TWSEMCPServer/tools/<...>.py
    startLine: <s>
    endLine: <e>
    digest: sha256:<hex>
    certainty: static
edges: []
review:
  - action: create
    by: agent
---
```

EARS body — ONE sentence (match the suspended-day template), then the Source block line:
```
## EARS

WHEN the MCP client invokes the `<tool_name>` tool (TWSE OpenAPI `<endpoint>`<, optional
`<filter_field>` filter via `<name_hint>`>, paginated), THE BAWAN SERVER SHALL return the
`<empty_data_type>` rendered row-by-row per the ported formatter, or "<empty-data message>" when
the endpoint yields no rows.

Source block: ListToolSpec entry at <file>:<startLine>-<endLine>.
```
Include the filter clause ONLY for the 9 tools that have `filter_field` (impl-map node map: #1,2,4,5,8,9
have `Name`; #10,13,14,15 have `公司名稱`); omit it for #3,6,7,11,12. Keep it to one sentence.

After authoring all 15: run `verify_citations` on them → all pass → set status per store convention
→ **human reviews + confirms** (impl-map KF-C1 gate). Do NOT start KF-C2 until confirmed.

## §4 Wiring hunks (KF-C2 / KF-C3)

Read the landing file first; match its existing structure exactly (function name, client var, loop
placement). Pattern:

`trading/market.py`:
```python
EXTRA_LIST_TOOLS: List[ListToolSpec] = [
    # §2 header comment, then the 9 Group-A entries VERBATIM (§0)
]
# inside register_tools(...), immediately after the existing P3E loop:
for spec in EXTRA_LIST_TOOLS:
    create_list_tool(mcp, spec, _client)
```
`company/basic_info.py`:
```python
# module level, near existing helpers: the 3 formatters + _COMPANY_NAME_HINT VERBATIM (§0)
EXTRA_LIST_TOOLS: List[ListToolSpec] = [
    # §2 header comment, then the 6 Group-B entries VERBATIM (§0)
]
# inside register_tools(...), after the two existing P3e loops:
for spec in EXTRA_LIST_TOOLS:
    create_list_tool(mcp, spec, _client)
```
Name the list `EXTRA_LIST_TOOLS` in both files (impl-map KF-R1; rename only if it collides, and
report). Never append to `P3E_LIST_TOOLS`/`P3E_COMPANY_TOOLS`.

## §5 Test policy (KF-C2/C3 registration, KF-C4 behaviour)

**Registration (extend the two contract tests):**
- `tests/contract/test_trading_market.py`: tool-name set now includes the 9 Group-A names;
  `assert len(cap.tools) == 19` (was 10); market+warrants tag count `== 23` (was 14). Update the
  `test_register_tools_registers_exactly_ten` name/assert if it hard-codes ten.
- `tests/contract/test_company_basic_info.py`: tool-name set includes the 6 Group-B names;
  `assert len(cap.tools) == 18` (was 12).

**Behaviour (KF-C4, template `test_company_basic_info.py:331+`):**
```python
def test_<tool>_renders_rows(...):
    client = scripted_server((200, <representative_body>, "application/json"))
    spec = next(s for s in <module>.EXTRA_LIST_TOOLS if s.name == "<tool_name>")
    out = create_list_tool(FastMCP("t"), spec, client=client)()
    assert <exact expected output>
```
Coverage matrix (target ~15–25 tests): for **each** of the 15 tools a happy-path render (1–2
representative rows → exact output) **and** an empty-data path (assert the `empty_data_type`
message); for the 9 filter tools a name-filter-narrows test + a no-match test (assert
`MSG_NO_MATCHING_DATA`); for a representative subset (≥3, one per group) a pagination test
(`Limit`/`Offset` → correct `Page`). Script representative bodies from the endpoint's documented
field set (the reference `tool_field_dependencies.py` lists required fields per endpoint — reuse).

## §6 Gates (per task; impl-map worker rule 4)

- Scoped pytest for the touched module's contract tests → green.
- `lint-imports` → 0 broken contracts.
- Scoped `ruff check` on touched files → fix introduced warnings, tolerate inherited.
- From KF-C4 onward: full `uv run pytest -q` → 0 failed.
- KF-C5: `build_server()` zero-warning; tool-count probe 167→182; the 3 research import-linter
  contracts green; full suite green.

## §7 Authored specs

C has **no authored business logic** — all 15 entries + 3 formatters are verbatim (§0). The only
authored artifacts are the `EXTRA_LIST_TOOLS` containers, the two register loops (§4), and the test
scaffolding (§5). No new source modules, no factory/client change (impl-map KF-R5).

## §8 Trace

| tool | node id | group | landing | ref range | task |
|---|---|---|---|---|---|
| get_stocks_no_price_change_first_five_days | bawan.marketdata.stocks-no-price-change-first-five-days | A | trading/market.py | market.py:18–24 | C1,C2 |
| get_suspended_day_trading_history | bawan.marketdata.suspended-day-trading-history | A | trading/market.py | market.py:~39–45 | C1,C2 |
| get_cross_market_trading_info | bawan.marketdata.cross-market-trading-info | A | trading/market.py | market.py:~46–52 | C1,C2 |
| get_odd_lot_trading_quotes | bawan.marketdata.odd-lot-trading-quotes | A | trading/market.py | market.py:~52–58 | C1,C2 |
| get_suspended_trading_stocks | bawan.marketdata.suspended-trading-stocks | A | trading/market.py | market.py:~59–65 | C1,C2 |
| get_block_trades_monthly | bawan.marketdata.block-trades-monthly | A | trading/market.py | market.py:~79–85 | C1,C2 |
| get_block_trades_yearly | bawan.marketdata.block-trades-yearly | A | trading/market.py | market.py:~85–91 | C1,C2 |
| get_first_listed_foreign_stocks_daily | bawan.marketdata.first-listed-foreign-stocks-daily | A | trading/market.py | market.py:~91–97 | C1,C2 |
| get_stock_price_changes | bawan.marketdata.stock-price-changes | A | trading/market.py | market.py:~105–111 | C1,C2 |
| get_companies_with_ownership_changes | bawan.marketdata.companies-with-ownership-changes | B | company/basic_info.py | basic_info.py:~57–64 | C1,C3 |
| get_companies_ownership_changes_business_scope | bawan.marketdata.companies-ownership-changes-business-scope | B | company/basic_info.py | basic_info.py:~64–71 | C1,C3 |
| get_companies_ownership_changes_business_scope_trading | bawan.marketdata.companies-ownership-changes-business-scope-trading | B | company/basic_info.py | basic_info.py:~71–78 | C1,C3 |
| get_company_ceo_dual_role | bawan.marketdata.company-ceo-dual-role | B | company/basic_info.py | basic_info.py:~78–85 | C1,C3 |
| get_companies_cumulative_voting | bawan.marketdata.companies-cumulative-voting | B | company/basic_info.py | basic_info.py:~85–92 | C1,C3 |
| get_company_shareholder_proposal_exercise | bawan.marketdata.company-shareholder-proposal-exercise | B | company/basic_info.py | basic_info.py:~92–99 | C1,C3 |

Formatters `_fmt_ownership_change`/`_fmt_cumulative_voting`/`_fmt_proposal_exercise` +
`_COMPANY_NAME_HINT` → `company/basic_info.py`, KF-C3, verbatim (basic_info.py:19–46).

`~` = anchor is the endpoint line; the worker confirms the exact `ListToolSpec(` … `),` range in the
file before citing (impl-map gives endpoint anchor lines; entries are ~6–7 lines).