# P2a (market_data domain) Implementation Plan

**Plan:** `/mnt/md0/raid0_home/sensei/works/stock/../../../docs/design/2026-12-12-bawan-p2a-marketdata-plan.md`
**Spec authority:** 66 confirmed `bawan.marketdata.*` nodes in `../../../.wagui/stores/bawan/specs/requirements/` + design doc `../../../docs/design/2026-12-12-bawan-implementation-design.md`.
**Implementation map:** `bawan/p2a-impl-map.md` (all 66 spec `sources[]` verified to resolve against `TWSEMCPServer/` reference; per-node interfaces/deps there — this plan orchestrates them into an executable TDD sequence; consult the map for exhaustive per-node detail).
**Oracle / ground truth:** `TWSEMCPServer/` reference code. Where a spec and the reference disagree → FLAG (under_review + event), never work around silently.
**Builds on:** P1 platform (`bawan/platform/`, 56 tests green, HEAD `cb91d11`).

---

## Goal

Implement the **marketdata domain** of `bawan-mcp`: the MCP-facing tools and the data-source clients behind them, for the 66 confirmed `bawan.marketdata.*` spec nodes. This is sub-phase **P2a** of P2 (the first of four P2 domains: marketdata → derivatives → chips → technical). On completion the server exposes the market-data tool surface (company, history, market, OTC, MOPS, ETF, macro, trading, realtime) backed by `bawan/sources/` clients, with the offline unit+contract gate green.

## Architecture

Two new top-level packages under `bawan-mcp/bawan/`, plus services:

- **`bawan/sources/`** — data-source clients (HTTP fetch + parse/normalize). Listed in P1 registry `_INFRASTRUCTURE_PACKAGES`, so **excluded from tool discovery** (they are not tools). Grouped by upstream: `columns.py` (shared normalization), `mops/`, `sitca/`, `twse/`, `tpex/`, `cbc/`, `ndc/`, `mis/`.
- **`bawan/market_data/`** — the MCP tools (discovered by the registry, tagged `twse`/`tpex`), grouped to mirror the reference `tools/` tree: `company/`, `history/`, `market/`, `otc/`, `mops/`, `etf/`, `macro/`, `trading/`, `realtime/`.
- **`bawan/market_data/services/`** — non-tool domain services (`market_snapshot`, `price_series`) consumed by tools and (later) research-domain tools. No tool decorators → not registered as tools.

Dependency flow (strictly forward): **A (foundation) → B (source clients) → C (services) → D (tools)**. Tools consume clients via the P1 `TWSEAPIClient` (shared HTTP: `fetch_data`/`fetch_company_data`/`fetch_latest_market_data`/`fetch_json`/`fetch_bytes`) and the P1 factory (`create_list_tool`/`create_company_tool`) for the uniform tools; custom tools call source clients directly.

## Scope decisions (user confirmed "GO", 2026-12-12)

1. **DEFER the ~44 unspecified simple company tools** (map Conflict #1: `SIMPLE_LIST_TOOLS`(6) + `SIMPLE_BASIC_INFO_TOOLS`(14) + `SIMPLE_ESG_TOOLS`(20) + `SIMPLE_FINANCIAL_TOOLS`(4) — referenced by the oracle but covered by **zero** spec nodes across all 11 domains). P2a builds the **66 confirmed spec nodes only**. The 44 are a uniform factory-loop add-on to mine + add later if full reference parity is wanted. → **Task D1 is scoped to `company-listing` only** (the 4 factory-list tools that ARE specified); the SIMPLE bundles are out of scope.
2. **DEFER chips-dependent tool parts to P2c** (map Conflicts #2, #3): `exright-day-trading-indices` needs `twtb4u` (day_trading, a `bawan.chips.*` node) and `otc-history` needs `utils/institutional` + `tpex insti_daily` + `margin_balance` (all chips). P2a builds the **marketdata-native parts** of those tools and defers the chips-dependent sub-tools/clients to **P2c**, recorded in the fidelity trace. No chips client is stubbed in P2a.

Conflicts #4 (date helpers) and #5 (formatters) are **P1 gaps**, not scope questions: P2a ports the missing helpers (Tasks A2, A3) from the reference. No user decision needed.

## Global Constraints

- **Stack:** Python ≥3.12 (env 3.13), `uv`, **synchronous** `requests`-based HTTP (P1 convention; FastMCP runs sync tools in worker threads). No async tool bodies.
- **fastmcp 4.1.3 / mcp ≥2.3.0 / pydantic 2.14.4.** Tool registration via P1 `registry.ToolRegistrar` / `register_all_tools` and `factory.create_list_tool`/`create_company_tool`; errors via `platform.decorators.handle_api_errors`; fastmcp imports exactly as verified in P1 (`fastmcp.tools.ToolResult`, `fastmcp.utilities.json_schema.compress_schema`, `fastmcp.server.middleware.*`, `fastmcp.exceptions.*`).
- **Offline tests only.** Every test runs with the autouse `block_network` fixture (`tests/conftest.py`, localhost-only). Source clients are tested against **canned fixtures** (recorded JSON/HTML/CSV samples under `tests/fixtures/`); no live network. Live-network checks, if any, are marked `@pytest.mark.integration` (deselected by default addopts `-m 'not integration'`).
- **Consumer-owns constants** (P1 convention): user-facing message strings live in the consuming module, not a shared constants file.
- **Spec fidelity:** each task lists the `bawan.marketdata.*` nodes it implements; the fidelity trace matrix maps all 66 → task → test. A node with no implementing task or no test → gate **blocked**.
- **No silent spec conflicts.** If implementation finds a spec/reference contradiction, stop that task, write an `under_review` node + event through the store API, and report — do not pick a side silently.
- **ruff** line-length 100, py312; commit per task; long pytest output redirected to a file and tail-read (P1 ledger convention).

## Review Focus

- **Source-client parsing** is the risk surface: each `bawan/sources/*` client must reproduce the reference's parse/normalize logic (column indexing, two-row MOPS headers, SITCA rowspan continuation, TPEx volume-unit changes, ROC date handling). Tests assert against canned reference-shaped fixtures.
- **Factory vs custom split:** uniform tools use the P1 factory (loop over specs); tools with bespoke logic (aggregation, multi-source merge, backward-adjust, ROC anchoring) are custom. Don't over-abstract custom tools into the factory.
- **Scope discipline:** D1 builds only `company-listing` (4 tools); the 44 SIMPLE bundles are deferred. Chips-dependent sub-tools are deferred to P2c, not stubbed.
- **Service placement:** `market_snapshot`/`price_series` are non-tool services under `market_data/services/` — confirm they are not picked up as tool modules.
- **No cross-domain imports:** P2a must not import from `bawan.chips.*`/`bawan.derivatives.*`/`bawan.technical.*` (deferred). The two chips-dependent tools ship their marketdata-native parts only.

## File Structure

```
bawan-mcp/
  bawan/
    platform/                      # P1 — existing (errors, date_helper, pagination, formatters,
                                    #   circuit_breaker, deadline, http_transport, http, api_client,
                                    #   structured, response_limit, decorators, params, validation,
                                    #   factory, types, registry, server, app)
    sources/                       # P2a — NEW, registry-excluded (data-source clients)
      __init__.py
      columns.py                   # A1: column_index, qualified_fields
      mops/
        __init__.py
        client.py                  # B1: mops_post, parse_html_table, MopsQueryError
        legacy.py                  # B1: two_row_header, MOPS_LEGACY_HIDDEN_FIELDS
        financial_statements.py    # B6: financial_statement (t164sb03/04/05)
        monthly_revenue.py         # B6: monthly_revenue (t05st10_ifrs)
        t35sc09.py                 # B6: treasury_buybacks (ajax_t35sc09)
        investor_conference.py     # B6: investor_conferences (legacy ajax_t100sb02_1)
        major_news.py              # B6: company_news/market_news/news_detail (t05st01/02)
      sitca/
        __init__.py
        client.py                  # B2: available_months/query_rows/holdings_months/
                                   #   holdings_by_class/parse_holdings/fund_name_key
      twse/
        __init__.py
        bwibbu.py                  # B3: valuation_ratios (BWIBBU_d)
        fmnptk.py                  # B3: yearly_trading (FMNPTK)
        fmsrfk.py                  # B3: monthly_trading (FMSRFK)
        fmtqik.py                  # B3: market_turnover (FMTQIK)
        mi_5mins_hist.py           # B3: taiex_history (MI_5MINS_HIST)
        mi_index.py                # B3b: index_quotes/stock_quotes (MI_INDEX)
        stock_day.py               # B3: stock_day_month (STOCK_DAY)
        stock_day_avg.py           # B3: monthly_closes (STOCK_DAY_AVG)
        twt49u.py                  # B3: exright_results (TWT49U)
      tpex/
        __init__.py
        daily_quotes.py            # B4: otc_daily_quotes
        etf.py                     # B4: tpex_etfs/tpex_etf_detail
        ex_daily_q.py              # B4: otc_exright_results
        pe_qry_date.py             # B4: otc_valuation_ratios
        trading_stock.py           # B4: trading_stock_month
      cbc/
        __init__.py
        exchange_rates.py          # B5: get_exchange_rates (CBC BP01D01)
      ndc/
        __init__.py
        indicators.py              # B5: business_cycle (6099 zip) / pmi (6100 csv)
      mis/
        __init__.py
        stock_info.py              # B7: realtime getStockInfo.jsp
        etf_nav.py                 # B7: all_etf.txt NAV
    market_data/                   # P2a — NEW, discovered (MCP tools + services)
      __init__.py
      services/                    # C1/C2 — non-tool domain services
        __init__.py
        market_snapshot.py         # C1: industry_members/industry_of/market_snapshot
        price_series.py            # C2: fetch_daily_bars/adjust_bars/fetch_exright_events/months_back
      company/
        __init__.py
        listing.py                 # D1: 4 ListToolSpec + normalize_local_application
        basic_info.py              # D2: 9 custom company tools
        esg.py                     # D2: 3 custom ESG tools
        financials.py              # D2: profitability summary tool
        news.py                    # D2: company vs market news
      history/
        __init__.py
        simple.py                  # D3: stock-daily/stock-daily-avg/taiex-index-history/
                                   #   market-turnover/bwibbu-valuation (thin wrappers)
        monthly_yearly.py          # D3b: stock-monthly-yearly-history (2 tools, ROC)
        daily_close.py             # D3b: all-stocks-daily-close (aggregation)
        exright_indices.py         # D3b: exright-day-trading-indices (marketdata parts; twtb4u DEFERRED)
      market/
        __init__.py
        simple.py                  # D4: market-foreign/dividend-schedule/trading-etf/other-tools
        indices.py                 # D4b: market-indices (3 tools)
        statistics.py              # D4b: market-statistics (MI_5MINS)
      otc/
        __init__.py
        index.py                   # D5: otc-index
        odd_lot.py                 # D5: otc-odd-lot
        trading_halt.py            # D5: otc-trading-halt (2 tools)
        daily_close.py             # D5: otc-daily-close
        exright.py                 # D5: otc-exright
        valuation_holdings.py      # D5: otc-valuation-holdings (2 tools)
        history.py                 # D5: otc-history (marketdata parts; institutional DEFERRED)
      mops/
        __init__.py
        dividend.py                # D6: mops-dividend
        financial_statements.py    # D6: mops-financial-statements-tools (3)
        investor_conference.py     # D6: mops-investor-conference
        major_news.py              # D6: mops-major-news
        monthly_revenue.py         # D6: mops-monthly-revenue-tools
        treasury_guarantees.py     # D6: mops-treasury-guarantees (2)
      etf/
        __init__.py
        daily_nav.py               # D7: etf-daily-nav
        info.py                    # D7: etf-info
        monthly_stats.py           # D7: etf-monthly-stats
        holdings.py                # D7: etf-holdings
      macro/
        __init__.py
        exchange_rates.py          # D8: macro-exchange-rates
        ndc_indicators.py          # D8: macro-ndc-indicators (2)
      trading/
        __init__.py
        market.py                  # D9: trading-market (6 tools)
        warrants.py                # D9: warrants (4 tools)
      realtime/
        __init__.py
        stock_info.py              # D10: realtime-quote
  tests/
    unit/                          # per-module unit tests (offline, canned fixtures)
    contract/                      # tool-registration contract tests (discovery/tags/schema)
    fixtures/                      # recorded reference-shaped JSON/HTML/CSV samples
```

*Module-level grouping above is the target; exact per-tool function layout follows the reference files cited in the map. A task may create one module per reference file or group small siblings — decide at implementation, keep the registry's `source_tags` mapping (`bawan.market_data={twse,tpex}`) intact.*

---

## Execution order & dependencies

```
A1 (columns) ──┬─→ A2 (dates)        A3 (formatters)
               │
               ├─→ B1 (MOPS core) ─→ B6 (MOPS gateways) ─┐
               ├─→ B2 (SITCA) ───────────────────────────┤
               ├─→ B3 (TWSE rwd/exchangeReport) ─────────┤
               ├─→ B4 (TPEx) ────────────────────────────┤
               ├─→ B5 (CBC + NDC) ───────────────────────┤
               └─→ B7 (MIS) ─────────────────────────────┤
                                                          ├─→ C1 (market_snapshot)
                                                          ├─→ C2 (price_series)
                                                          └─→ D1..D10 (tools)
```

**Linear task order (TDD, commit each):** A1 → A2 → A3 → B1 → B2 → B3 → B3b → B4 → B5 → B7 → B6 → C1 → C2 → D1 → D3 → D4 → D5 → D6 → D7 → D8 → D9 → D10 → D2.
(D2 company-custom last: it depends on A3 formatters + the most endpoints, and is the highest-complexity tool group.)

---

## Fidelity Trace Matrix (66 spec nodes → task → test)

> `cx` from map. "Test" = the unit/contract test file(s) that cite the node. Deferred sub-parts noted.

| spec node (suffix) | cx | task | test |
|---|---|---|---|
| column-normalization | S | A1 | tests/unit/test_columns.py |
| (date helpers — P1 gap) | S | A2 | tests/unit/test_date_helper_ext.py |
| (formatters — P1 gap) | S | A3 | tests/unit/test_formatters_ext.py |
| mops-client | M | B1 | tests/unit/test_mops_client.py |
| mops-legacy | S | B1 | tests/unit/test_mops_legacy.py |
| sitca-client | C | B2 | tests/unit/test_sitca_client.py |
| bwibbu-source | S | B3 | tests/unit/test_twse_bwibbu.py |
| fmnptk-source | S | B3 | tests/unit/test_twse_fmnptk.py |
| fmsrfk-source | S | B3 | tests/unit/test_twse_fmsrfk.py |
| fmtqik-source | S | B3 | tests/unit/test_twse_fmtqik.py |
| mi-5mins-source | S | B3 | tests/unit/test_twse_mi_5mins.py |
| stock-daily-source | S | B3 | tests/unit/test_twse_stock_day.py |
| stock-daily-avg-source | S | B3 | tests/unit/test_twse_stock_day_avg.py |
| twt49u-source | S | B3 | tests/unit/test_twse_twt49u.py |
| mi-index | M | B3b | tests/unit/test_twse_mi_index.py |
| tpex-daily-quotes | M | B4 | tests/unit/test_tpex_daily_quotes.py |
| tpex-etf | M | B4 | tests/unit/test_tpex_etf.py |
| tpex-ex-daily-q | M | B4 | tests/unit/test_tpex_ex_daily_q.py |
| tpex-pe-qry-date | S | B4 | tests/unit/test_tpex_pe_qry_date.py |
| tpex-trading-stock | M | B4 | tests/unit/test_tpex_trading_stock.py |
| exchange-rates | M | B5 | tests/unit/test_cbc_exchange_rates.py |
| ndc-indicators | M | B5 | tests/unit/test_ndc_indicators.py |
| realtime-quote (source) | M | B7 | tests/unit/test_mis_stock_info.py |
| etf-daily-nav (source) | M | B7 | tests/unit/test_mis_etf_nav.py |
| mops-financial-statements | M | B6 | tests/unit/test_mops_financial_statements.py |
| mops-monthly-revenue | M | B6 | tests/unit/test_mops_monthly_revenue.py |
| mops-t35sc09 | M | B6 | tests/unit/test_mops_t35sc09.py |
| mops-investor-conference (source) | M | B6 | tests/unit/test_mops_investor_conference.py |
| mops-major-news (source) | M | B6 | tests/unit/test_mops_major_news.py |
| market-snapshot | M | C1 | tests/unit/test_market_snapshot.py |
| price-series | C | C2 | tests/unit/test_price_series.py |
| company-listing | M | D1 | tests/contract/test_company_listing.py |
| stock-daily | S | D3 | tests/contract/test_history_simple.py |
| stock-daily-avg | S | D3 | tests/contract/test_history_simple.py |
| taiex-index-history | S | D3 | tests/contract/test_history_simple.py |
| market-turnover | S | D3 | tests/contract/test_history_simple.py |
| bwibbu-valuation | S | D3 | tests/contract/test_history_simple.py |
| stock-monthly-yearly-history | M | D3b | tests/contract/test_history_monthly_yearly.py |
| all-stocks-daily-close | M | D3b | tests/contract/test_history_daily_close.py |
| exright-day-trading-indices | C | D3b | tests/contract/test_history_exright_indices.py *(twtb4u part DEFERRED→P2c)* |
| market-foreign | S | D4 | tests/contract/test_market_simple.py |
| dividend-schedule | S | D4 | tests/contract/test_market_simple.py |
| trading-etf | S | D4 | tests/contract/test_market_simple.py |
| other-tools | S | D4 | tests/contract/test_market_simple.py |
| market-indices | M | D4b | tests/contract/test_market_indices.py |
| market-statistics | M | D4b | tests/contract/test_market_statistics.py |
| otc-index | S | D5 | tests/contract/test_otc_index.py |
| otc-odd-lot | S | D5 | tests/contract/test_otc_odd_lot.py |
| otc-trading-halt | M | D5 | tests/contract/test_otc_trading_halt.py |
| otc-daily-close | M | D5 | tests/contract/test_otc_daily_close.py |
| otc-exright | M | D5 | tests/contract/test_otc_exright.py |
| otc-valuation-holdings | M | D5 | tests/contract/test_otc_valuation_holdings.py |
| otc-history | C | D5 | tests/contract/test_otc_history.py *(institutional parts DEFERRED→P2c)* |
| mops-dividend | M | D6 | tests/contract/test_mops_dividend.py |
| mops-financial-statements-tools | M | D6 | tests/contract/test_mops_financial_statements.py |
| mops-investor-conference (tool) | M | D6 | tests/contract/test_mops_investor_conference.py |
| mops-major-news (tool) | M | D6 | tests/contract/test_mops_major_news.py |
| mops-monthly-revenue-tools | M | D6 | tests/contract/test_mops_monthly_revenue.py |
| mops-treasury-guarantees | M | D6 | tests/contract/test_mops_treasury_guarantees.py |
| etf-daily-nav (tool) | M | D7 | tests/contract/test_etf_daily_nav.py |
| etf-info | M | D7 | tests/contract/test_etf_info.py |
| etf-monthly-stats | M | D7 | tests/contract/test_etf_monthly_stats.py |
| etf-holdings | C | D7 | tests/contract/test_etf_holdings.py |
| macro-exchange-rates | S | D8 | tests/contract/test_macro_exchange_rates.py |
| macro-ndc-indicators | M | D8 | tests/contract/test_macro_ndc.py |
| trading-market | C | D9 | tests/contract/test_trading_market.py |
| warrants | C | D9 | tests/contract/test_warrants.py |
| realtime-quote (tool) | M | D10 | tests/contract/test_realtime_quote.py |
| company-basic-info | C | D2 | tests/contract/test_company_basic_info.py |
| company-esg | C | D2 | tests/contract/test_company_esg.py |
| company-financials | C | D2 | tests/contract/test_company_financials.py |
| company-news | M | D2 | tests/contract/test_company_news.py |

*Note: four nodes span a source client AND an MCP tool, so each is traced to both halves (the gate requires both implemented + tested): `mops-investor-conference` + `mops-major-news` (source B6 / tool D6), and `realtime-quote` (source B7 / tool D10) + `etf-daily-nav` (source B7 / tool D7).*

---

## Gate (green-or-blocked)

P2a is **green** only when ALL hold; any miss → **blocked**, stop and report:

1. **Offline unit+contract suite GREEN:** `uv run pytest tests/unit tests/contract -q` passes (network blocked; no live calls). Output redirected to a file, tail-read.
2. **Fidelity complete:** every one of the 66 `bawan.marketdata.*` nodes maps to an implemented task and a passing test (trace matrix above), EXCEPT the explicitly deferred sub-parts (D1 SIMPLE bundles; `exright-day-trading-indices` twtb4u sub-tool; `otc-history` institutional/flows sub-tools) which are recorded as deferred→P2c in the ledger + fidelity trace, not silently dropped.
3. **No unresolved spec conflicts:** every spec/reference contradiction found during implementation is written to the store as `under_review` + event; none left silently resolved.
4. **Artifacts committed:** each task committed; P2a ledger (`../../../docs/design/2026-12-12-bawan-p2a-ledger.md`) + verification report updated; git tree clean at HEAD.
5. **No cross-domain leakage:** P2a imports nothing from `bawan.chips.*`/`bawan.derivatives.*`/`bawan.technical.*`; `discover_tool_modules()` lists only market_data tool modules; `sources/` stays excluded.

---

### Task A1 — Column normalization (`bawan/sources/columns.py`)

**Spec:** `column-normalization` (OT, S). **Reference:** `TWSEMCPServer/sources/columns.py:8-36`.
**Files:** create `bawan/sources/__init__.py`, `bawan/sources/columns.py`; test `tests/unit/test_columns.py`.
**Interfaces:** `column_index(header, name) -> int` — locate a column by its header name (the shared locator every source client uses); `qualified_fields(...)` — qualify/prefix field names for multi-table sources. *Exact signatures + semantics ported from reference `columns.py:8-36`.*
**TDD:** (1) write `test_columns.py` against a canned reference-shaped header row — assert `column_index` finds a named column, handles a missing column, and `qualified_fields` yields expected qualified names → RED (module absent). (2) port `columns.py` → GREEN. (3) ruff clean; commit.
**Done:** both helpers match reference behavior; test green; `bawan.sources` importable.
**Notes:** PREREQ for every B task — implement first. No P1 dependency.

### Task A2 — Date-helper extensions (`bawan/platform/date_helper.py`)

**Spec:** P1 gap (Conflict #4); needed by `stock-monthly-yearly-history`, `taiex-index-history`, most OTC tools. **Reference:** `TWSEMCPServer/utils/date_helper.py`.
**Files:** MODIFY `bawan/platform/date_helper.py` (additive — keep `taipei_today`); test `tests/unit/test_date_helper_ext.py`.
**Interfaces (add):** `roc_date(...)`, `roc_to_ad(roc) -> str/date`, `ad_to_roc(...) -> str`, `slash_date(...)`, `parse_roc_date(...) -> date`, `roc_day(...) -> str` (ROC-year ↔ AD conversion + ROC day formatting;民國 year ≤200 → +1911, matching P1 `validation.py` ROC convention). *Exact signatures ported from reference `utils/date_helper.py`.*
**TDD:** (1) write `test_date_helper_ext.py` — assert `roc_to_ad`/`ad_to_roc` round-trip known dates (e.g. 民國 112 → 2023), `parse_roc_date` parses `112/01/15`, `roc_day` formats a date to ROC day string, edge cases (year boundary, ≤200 ROC) → RED. (2) port helpers → GREEN. (3) commit.
**Done:** all six helpers match reference; `taipei_today` untouched; test green.
**Notes:** additive to a P1 module — do not change existing `taipei_today` behavior or its test.

### Task A3 — Formatter extensions (`bawan/platform/formatters.py`)

**Spec:** P1 gap (Conflict #5); needed by `market-indices`, `company-esg`, many list tools. **Reference:** `TWSEMCPServer/utils/formatters.py`.
**Files:** MODIFY `bawan/platform/formatters.py` (additive); test `tests/unit/test_formatters_ext.py`.
**Interfaces (add):** `format_multiple_records(...)`, `is_empty_or_na(v) -> bool`, `has_meaningful_data(row) -> bool`, `filter_meaningful_fields(row) -> dict`, `format_meaningful_fields_only(...)`, `printed(...)`, `plain(...)`, `truncate(s, n)`, `create_simple_list_formatter(...) -> DataFormatter`. *Exact signatures ported from reference `utils/formatters.py`; `create_simple_list_formatter` returns a P1 `types.DataFormatter`.*
**TDD:** (1) write `test_formatters_ext.py` — assert `is_empty_or_na`/`has_meaningful_data`/`filter_meaningful_fields` on NA/empty/blank rows, `format_multiple_records` renders N records, `create_simple_list_formatter` produces a `DataFormatter` callable, `truncate` respects length → RED. (2) port helpers → GREEN. (3) commit.
**Done:** all nine helpers match reference; existing P1 formatters untouched; test green.

> Source-client tasks below are listed in **execution order** (`B1→B2→B3→B3b→B4→B5→B7→B6`); B6 runs late because it depends on B1's MOPS core. Each client is ported from the cited reference file and tested against a **canned fixture** under `tests/fixtures/` (recorded reference-shaped JSON/HTML/CSV), never live network. Consult `bawan/p2a-impl-map.md` §1 for exact reference `file:lines` and per-node interfaces.

### Task B1 — MOPS client core (`bawan/sources/mops/`)

**Spec:** `mops-client` (M), `mops-legacy` (S). **Reference:** `TWSEMCPServer/utils/mops.py` (`mops_post`, `parse_html_table`, `MopsQueryError`); `TWSEMCPServer/sources/mops/legacy.py` (`two_row_header`, `MOPS_LEGACY_HIDDEN_FIELDS`).
**Files:** create `bawan/sources/mops/__init__.py`, `client.py`, `legacy.py`; tests `tests/unit/test_mops_client.py`, `test_mops_legacy.py`; fixtures `tests/fixtures/mops/*.html`.
**Interfaces:** `mops_post(...)` (POST to a MOPS endpoint, handling its auth/cookies), `parse_html_table(html) -> list[dict]`, `MopsQueryError(Exception)`, `two_row_header(...)` (collapse MOPS two-row headers into one), `MOPS_LEGACY_HIDDEN_FIELDS`.
**TDD:** (1) prepare canned MOPS HTML fixtures; tests assert `parse_html_table` extracts the expected rows, `two_row_header` collapses a two-row header, `mops_post` builds the correct request → RED. (2) port `client.py` + `legacy.py` → GREEN. (3) ruff; commit.
**Done:** parse logic matches reference against fixtures; MOPS is HTML-based (not JSON) so fixtures are HTML samples; no live network.
**Notes:** B6 depends on this. Implement right after A1.

### Task B2 — SITCA client (`bawan/sources/sitca/`)

**Spec:** `sitca-client` (C — most complex parser). **Reference:** `TWSEMCPServer/sources/sitca/*` (ASP.NET postback: `__VIEWSTATE`/`__EVENTVALIDATION` round-trip; rowspan continuation in holdings tables).
**Files:** create `bawan/sources/sitca/__init__.py`, `client.py`; tests `tests/unit/test_sitca_client.py`; fixtures `tests/fixtures/sitca/*.html`.
**Interfaces:** `available_months(...)`, `query_rows(...)`, `holdings_months(...)`, `holdings_by_class(...)`, `parse_holdings(html)`, `fund_name_key(...)`; postback flow = initial GET to harvest `__VIEWSTATE`, then POST.
**TDD:** canned SITCA HTML fixtures; tests assert postback-token harvest, `parse_holdings` rowspan continuation, month listing → RED; port → GREEN.
**Done:** rowspan continuation reproduced exactly (the C-complexity risk); fixtures cover a multi-class holdings table.

### Task B3 — TWSE rwd / exchangeReport clients (`bawan/sources/twse/`)

**Spec:** `bwibbu-source`, `fmnptk-source`, `fmsrfk-source`, `fmtqik-source`, `mi-5mins-source`, `stock-daily-source`, `stock-daily-avg-source`, `twt49u-source` (all S). **Reference:** `TWSEMCPServer/sources/twse/{bwibbu,fmnptk,fmsrfk,fmtqik,mi_5mins_hist,stock_day,stock_day_avg,twt49u}.py`.
**Files:** create `bawan/sources/twse/__init__.py` + 8 client modules; tests `tests/unit/test_twse_<name>.py`; fixtures `tests/fixtures/twse/*.json`.
**Interfaces:** one module per endpoint, each a fetch (via P1 `TWSEAPIClient.fetch_data`/`fetch_json`) + normalize (A1 `column_index`/`qualified_fields`, A2 ROC date helpers): `valuation_ratios(...)`, `yearly_trading(...)`, `monthly_trading(...)`, `market_turnover(...)`, `taiex_history(...)`, `stock_day_month(...)`, `monthly_closes(...)`, `exright_results(...)`.
**TDD:** [loop] establish the pattern on the first module (`stock_day`), test fetch+normalize against a canned fixture → RED; replicate across the remaining 7 → GREEN each.
**Done:** all 8 modules match reference parse behavior; ROC dates via A2.
**Notes:** uses A1 + A2. Uniform — pattern once, then replicate.

### Task B3b — TWSE MI_INDEX client (`bawan/sources/twse/mi_index.py`)

**Spec:** `mi-index` (M). **Reference:** `TWSEMCPServer/sources/twse/mi_index.py`.
**Interface:** `index_quotes(...)`, `stock_quotes(...)` (MI_INDEX multi-table payload).
**TDD:** canned fixture; tests parse both tables → RED; port → GREEN.

### Task B4 — TPEx clients (`bawan/sources/tpex/`)

**Spec:** `tpex-daily-quotes` (M), `tpex-etf` (M), `tpex-ex-daily-q` (M), `tpex-pe-qry-date` (S), `tpex-trading-stock` (M). **Reference:** `TWSEMCPServer/sources/tpex/{daily_quotes,etf,ex_daily_q,pe_qry_date,trading_stock}.py`.
**Files:** create `bawan/sources/tpex/__init__.py` + 5 modules; tests; fixtures `tests/fixtures/tpex/*.json`.
**Interfaces:** `otc_daily_quotes(...)`, `tpex_etfs(...)`/`tpex_etf_detail(...)`, `otc_exright_results(...)`, `otc_valuation_ratios(...)`, `trading_stock_month(...)`. **TPEx volume-unit changes** (map §1) must be normalized as the reference does.
**TDD:** [loop] canned fixtures per endpoint; tests assert fetch + normalize (volume units, dates) → RED; port → GREEN.

### Task B5 — CBC + NDC clients (`bawan/sources/cbc/`, `bawan/sources/ndc/`)

**Spec:** `exchange-rates` (M), `ndc-indicators` (M). **Reference:** `TWSEMCPServer/sources/cbc/exchange_rates.py` (CBC `BP01D01`, ~1.3MB JSON); `TWSEMCPServer/sources/ndc/indicators.py` (business_cycle = NDC zip 6099; pmi = NDC csv 6100).
**Files:** create `bawan/sources/cbc/{__init__,exchange_rates}.py`, `bawan/sources/ndc/{__init__,indicators}.py`; tests; fixtures.
**Interfaces:** `get_exchange_rates(...)` (parse the large CBC JSON, trim to latest/relevant); `business_cycle(...)` (unzip 6099 + parse), `pmi(...)` (parse csv 6100).
**TDD:** canned fixtures (a trimmed sample of the large JSON, a small zip, a csv sample); tests parse + trim → RED; port → GREEN.
**Notes:** `cbc.gov.tw` is in P1 `NON_STRICT_X509_SITES` — reuse `http_transport.new_site_session` for its SSL handling.

### Task B7 — MIS helpers (`bawan/sources/mis/`)

**Spec:** source layer for `realtime-quote` (tool → D10) and `etf-daily-nav` (tool → D7) — traced as their "(source)" halves; no dedicated node of its own. **Reference:** `TWSEMCPServer/sources/mis/` (`getStockInfo.jsp` realtime; `all_etf.txt` NAV).
**Files:** create `bawan/sources/mis/{__init__,stock_info,etf_nav}.py`; tests; fixtures.
**Interfaces:** `realtime_quote(...)`/`get_stock_info(...)` (`getStockInfo.jsp`), `etf_nav(...)` (parse `all_etf.txt`).
**TDD:** canned fixtures; tests parse → RED; port → GREEN.

### Task B6 — MOPS gateways (`bawan/sources/mops/`)

**Spec:** `mops-financial-statements` (M), `mops-monthly-revenue` (M), `mops-t35sc09` (M), `mops-investor-conference` (M), `mops-major-news` (M). **Reference:** `TWSEMCPServer/sources/mops/{financial_statements,monthly_revenue,t35sc09,investor_conference,major_news}.py`.
**Files:** create 5 gateway modules under `bawan/sources/mops/`; tests `tests/unit/test_mops_<name>.py`; fixtures.
**Interfaces:** `financial_statement(...)` (t164sb03/04/05), `monthly_revenue(...)` (t05st10_ifrs), `treasury_buybacks(...)` (ajax_t35sc09), `investor_conferences(...)` (legacy ajax_t100sb02_1), `company_news/market_news/news_detail(...)` (t05st01/02).
**TDD:** [loop] canned fixtures; each gateway test drives B1's `mops_post`+`parse_html_table` (+ `two_row_header` where legacy) → RED; port → GREEN.
**Depends on:** B1 (core) — and `investor_conferences` on B1 `legacy.py`.

> Tool tasks (D) register through the P1 factory/registry; **contract tests** assert discovery, `source_tags` (`bawan.market_data={twse,tpex}`), tool names, and `empty_data_type`, while **unit tests** cover bespoke logic against canned fixtures. Reference source files for each node are cited per-node in `bawan/p2a-impl-map.md` §1.

### Task C1 — Market-snapshot service (`bawan/market_data/services/market_snapshot.py`)

**Spec:** `market-snapshot` (M). **Reference:** map §1 (`TWSEMCPServer/services/market_snapshot.py`).
**Files:** create `bawan/market_data/services/__init__.py`, `market_snapshot.py`; test `tests/unit/test_market_snapshot.py`.
**Interfaces:** `industry_members(...)`, `industry_of(...)`, `market_snapshot(...)` — non-tool domain service (no decorators), consumed by tools + future research domain.
**TDD:** canned fixtures; tests the aggregation logic → RED; port → GREEN.
**Done:** service importable; confirm `discover_tool_modules()` does **not** list it (no tool decorators).

### Task C2 — Price-series service (`bawan/market_data/services/price_series.py`)

**Spec:** `price-series` (C). **Reference:** map §1 (`TWSEMCPServer/services/price_series.py`).
**Interfaces:** `fetch_daily_bars(...)`, `adjust_bars(...)` (backward-adjust via exright events), `fetch_exright_events(...)`, `months_back(...)`.
**TDD:** canned fixtures; tests the backward-adjust math (adjust_bars applies exright events correctly) + `months_back` window → RED; port → GREEN.
**Depends on:** B3 (`twt49u` exright results, `stock_day`). **Notes:** C-complexity — the adjustment math is the risk; test against a fixture with a known exright event.

### Task D1 — Company listing (`bawan/market_data/company/listing.py`)

**Spec:** `company-listing` (M) — **scope: the 4 factory-list tools + `normalize_local_application` ONLY**; the ~44 SIMPLE bundles are DEFERRED (scope decision #1). **Reference:** map §1 (`TWSEMCPServer/tools/company/basic_info.py` ListToolSpec block; `normalize_local_application`).
**Files:** create `bawan/market_data/company/__init__.py`, `listing.py`; test `tests/contract/test_company_listing.py`.
**Interface:** 4 `ListToolSpec` registered via P1 `create_list_tool`; `normalize_local_application(...)`.
**TDD:** contract test asserts the 4 tools register with correct names/tags/`empty_data_type`; unit test for `normalize_local_application` against a fixture → RED; implement → GREEN.
**Notes:** SCOPE-GATED — do **not** add `SIMPLE_*` bundles.

### Task D2 — Company custom tools (`bawan/market_data/company/`)

**Spec:** `company-basic-info` (C, 9 tools), `company-esg` (C, 3), `company-financials` (C, 1 profitability summary), `company-news` (M). **Reference:** map §1 (`tools/company/{basic_info,esg,financials,news}.py`, custom ranges per map).
**Files:** create `basic_info.py`, `esg.py`, `financials.py`, `news.py`; tests `tests/contract/test_company_*.py`.
**Interface:** custom tools — `create_company_tool` where uniform, else direct source-client calls + A3 formatters. News = company vs market split.
**TDD:** contract tests assert registration/schema; unit tests for bespoke logic (esg aggregation, financials summary) against fixtures → RED; implement → GREEN.
**Depends on:** A3 formatters + B6 (mops news) + source clients. **Notes:** highest complexity, most endpoints — implement LAST.

### Task D3 — Simple history tools (`bawan/market_data/history/simple.py`)

**Spec:** `stock-daily`, `stock-daily-avg`, `taiex-index-history`, `market-turnover`, `bwibbu-valuation` (all S). **Reference:** map §1 (`tools/history/*`).
**Interface:** thin wrappers — each a `ListToolSpec`/`create_list_tool` over the B3 client.
**TDD:** contract test asserts the 5 tools register with correct tags/schema → RED; implement → GREEN.
**Notes:** thin — spec declarations + client wiring.

### Task D3b — History custom tools (`bawan/market_data/history/`)

**Spec:** `stock-monthly-yearly-history` (M, 2 tools, ROC), `all-stocks-daily-close` (M, aggregation), `exright-day-trading-indices` (C, 3 tools). **Reference:** map §1.
**Files:** create `monthly_yearly.py`, `daily_close.py`, `exright_indices.py`; tests `tests/contract/test_history_*.py`.
**Interface:** `stock_monthly_yearly_history` (2 tools, ROC anchor via A2), `all_stocks_daily_close` (aggregate across tickers), `exright_day_trading_indices` (3 tools).
**TDD:** contract + unit tests against fixtures; test ROC anchoring + cross-ticker aggregation → RED; implement → GREEN.
**Scope:** `exright-day-trading-indices` — marketdata-native parts only; the `twtb4u` (day_trading) sub-tool is **DEFERRED→P2c** (decision #2), recorded in fidelity trace.

### Task D4 — Market tools (`bawan/market_data/market/`)

**Spec:** `market-foreign`, `dividend-schedule`, `trading-etf`, `other-tools` (D4 simple, S); `market-indices` (M, 3 tools), `market-statistics` (M, MI_5MINS) (D4b). **Reference:** map §1 (`tools/market/*`).
**Files:** create `simple.py` (4 thin), `indices.py` (3), `statistics.py`; tests `tests/contract/test_market_*.py`.
**Interface:** simple = ListToolSpec wrappers; market-indices = 3 tools (uses A3 `format_multiple_records`); market-statistics = MI_5MINS.
**TDD:** contract tests assert registration; unit test for indices formatting against a fixture → RED; implement → GREEN.

### Task D5 — OTC tools (`bawan/market_data/otc/`)

**Spec:** `otc-index` (S), `otc-odd-lot` (S), `otc-trading-halt` (M, 2), `otc-daily-close` (M), `otc-exright` (M), `otc-valuation-holdings` (M, 2), `otc-history` (C). **Reference:** map §1 (`tools/otc/*`) + B4 TPEx clients.
**Files:** create `index.py`, `odd_lot.py`, `trading_halt.py`, `daily_close.py`, `exright.py`, `valuation_holdings.py`, `history.py`; tests `tests/contract/test_otc_*.py`.
**Interface:** one module per tool group; B4 TPEx clients + A2 ROC dates.
**TDD:** contract + unit tests against fixtures → RED; implement → GREEN.
**Scope:** `otc-history` — marketdata-native parts only; the institutional / `insti_daily` / `margin_balance` (flows) sub-tools are **DEFERRED→P2c** (decision #2), recorded in fidelity trace.

### Task D6 — MOPS tools (`bawan/market_data/mops/`)

**Spec:** `mops-dividend` (M), `mops-financial-statements-tools` (M, 3), `mops-investor-conference` (M), `mops-major-news` (M), `mops-monthly-revenue-tools` (M), `mops-treasury-guarantees` (M, 2). **Reference:** map §1 (`tools/mops/*`) + B6 gateways.
**Files:** create `dividend.py`, `financial_statements.py`, `investor_conference.py`, `major_news.py`, `monthly_revenue.py`, `treasury_guarantees.py`; tests `tests/contract/test_mops_*.py`.
**Interface:** tools over the B6 gateways.
**TDD:** contract + unit tests against fixtures → RED; implement → GREEN.
**Note:** `mops-investor-conference` / `mops-major-news` each pair a B6 source client (done) with this D6 tool — the gate requires both halves.

### Task D7 — ETF tools (`bawan/market_data/etf/`)

**Spec:** `etf-daily-nav` (M), `etf-info` (M), `etf-monthly-stats` (M), `etf-holdings` (C). **Reference:** map §1 (`tools/etf/*`) + B7 (nav) + B2 (SITCA holdings) + B4 (tpex etf).
**Files:** create `daily_nav.py`, `info.py`, `monthly_stats.py`, `holdings.py`; tests `tests/contract/test_etf_*.py`.
**Interface:** etf-daily-nav (B7 `all_etf.txt`), etf-info (B4 `tpex_etf`), etf-monthly-stats, etf-holdings (B2 SITCA — C-complexity).
**TDD:** contract + unit tests against fixtures (etf-holdings SITCA parse) → RED; implement → GREEN.
**Depends on:** B2 + B7. **Notes:** etf-holdings is the C-complexity risk (SITCA rowspan parse).

### Task D8 — Macro tools (`bawan/market_data/macro/`)

**Spec:** `macro-exchange-rates` (S), `macro-ndc-indicators` (M, 2). **Reference:** map §1 (`tools/macro/*`) + B5 clients.
**Files:** create `exchange_rates.py`, `ndc_indicators.py`; tests `tests/contract/test_macro_*.py`.
**Interface:** macro-exchange-rates (B5 CBC), macro-ndc-indicators (2 tools over B5 NDC business_cycle + pmi).
**TDD:** contract + unit tests against fixtures → RED; implement → GREEN.

### Task D9 — Trading tools (`bawan/market_data/trading/`)

**Spec:** `trading-market` (C, 6 tools), `warrants` (C, 4 tools). **Reference:** map §1.
**Files:** create `market.py` (6), `warrants.py` (4); tests `tests/contract/test_trading_*.py`, `test_warrants.py`.
**Interface:** trading-market = 6 tools; warrants = 4 tools.
**TDD:** contract tests assert the 6+4 registrations + schema; unit tests for bespoke logic against fixtures → RED; implement → GREEN.

### Task D10 — Realtime quote (`bawan/market_data/realtime/stock_info.py`)

**Spec:** `realtime-quote` (M). **Reference:** map §1 + B7 MIS `getStockInfo.jsp`.
**Files:** create `bawan/market_data/realtime/__init__.py`, `stock_info.py`; test `tests/contract/test_realtime_quote.py`.
**Interface:** realtime-quote tool over the B7 MIS client.
**TDD:** contract test asserts registration; unit test for quote parsing against a fixture → RED; implement → GREEN.

---

## Plan self-review checklist (before presenting)

- [x] All 66 spec nodes appear in the fidelity trace matrix and map to exactly one task (deferred sub-parts noted).
- [x] Task order respects dependencies (A→B→C→D; B6 after B1; D2 last).
- [x] Scope decisions #1 (defer 44) and #2 (defer chips parts) embedded in D1/D3b/D5 + gate.
- [x] Every task has files, interfaces, TDD (RED→port→GREEN), done criteria.
- [x] Offline-only testing (canned fixtures; `block_network`).
- [ ] Cross-check a few reference `file:lines` against the actual `TWSEMCPServer/` tree at execution start (map already verified them).
- [ ] Present plan to user for confirm before executing.