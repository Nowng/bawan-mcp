# P2a Market-Data Port — Verification Report

**Date:** 2026-12-13 · **Repo:** `stock/bawan-mcp` @ HEAD `3963768` · **Spec store:** `.wagui/stores/bawan` (66 × `bawan.marketdata.*`, all `confirmed`)
**Plan:** `../../../docs/design/2026-12-12-bawan-p2a-marketdata-plan.md` · **Ledger:** `../../../docs/design/2026-12-12-bawan-p2a-implementation-ledger.md` · **Tracker:** `bawan/p2a-d-dispatch-tracker.md`

## 1. Verdict

**P2a PASSES all 5 close-out gates.** All 66 confirmed marketdata spec nodes are ported into `bawan/market_data/`, wired through the platform registry, and covered by passing tests. Three sub-parts are explicitly deferred to P2c (recorded below, not silently dropped). Full suite: **707 passed** (55.9 s).

## 2. Gate evidence

| # | Gate | Evidence | Status |
|---|------|----------|--------|
| 1 | Full suite green | `.venv/bin/python -m pytest tests/unit tests/contract -q` → **707 passed** at HEAD `3963768` (baseline 455 → D1 5003c2f → … → D5 3d5da24 margin → 3963768) | ✅ |
| 2 | Fidelity trace complete | All 66 store nodes map to a ported task + existing passing test file (matrix below); 3 deferred sub-parts recorded | ✅ |
| 3 | No unresolved spec conflicts | Store query: 66/66 nodes `status: confirmed`, **0** `under_review` nodes store-wide | ✅ |
| 4 | Artifacts committed | All Phase-D work committed (`5003c2f`…`3963768`); `git status` clean at report time | ✅ |
| 5 | No cross-domain leakage | `discover_tool_modules()` (`bawan/platform/registry.py:181`) returns `['bawan.market_data']`; grep shows only the registry skip-list config (`bawan.derivatives`/`chips`/`technical`, registry.py:56-58), no imports | ✅ |

## 3. Fidelity trace — 66 nodes

Per-task byte-level fidelity diffs against `TWSEMCPServer/` refs were run and recorded per group in the implementation ledger (A1-ruff, B2-ruff, B4-institutional, C1-register, D1-factory, D4-consolidation, D2-register-count, D5-otc-margin rulings). Tests are module-organized (they do not cite node ids), so the node→test mapping below is the canonical trace from the plan matrix, with planned test files replaced by actual on-disk files where names drifted during porting.

| # | node | size | task | tests | verdict |
|---|------|------|------|-------|---------|
| 1 | all-stocks-daily-close | M | D3b | `test_history_daily_close.py` | PORTED + TESTED ✓ |
| 2 | bwibbu-source | S | B3 | `test_stock_day.py`, `test_stock_day_avg.py`, `test_fmnptk.py`, `test_fmsrfk.py`, `test_fmtqik.py`, `test_mi_5mins_hist.py`, `test_bwibbu_d.py`, `test_twt49u.py` | PORTED + TESTED ✓ |
| 3 | bwibbu-valuation | S | D3 | `test_history_simple.py` | PORTED + TESTED ✓ |
| 4 | column-normalization | S | A1 | `test_columns.py` | PORTED + TESTED ✓ |
| 5 | company-basic-info | C | D2 | `test_company_basic_info.py` | PORTED + TESTED ✓ |
| 6 | company-esg | C | D2 | `test_company_esg.py` | PORTED + TESTED ✓ |
| 7 | company-financials | C | D2 | `test_company_financials.py` | PORTED + TESTED ✓ |
| 8 | company-listing | M | D1 | `test_company_listing.py` | PORTED + TESTED ✓ |
| 9 | company-news | M | D2 | `test_company_news.py` | PORTED + TESTED ✓ |
| 10 | dividend-schedule | S | D4 | `test_market_simple.py` | PORTED + TESTED ✓ |
| 11 | etf-daily-nav | M | B7 | `test_mis_etf_nav.py` | PORTED + TESTED ✓ |
| 12 | etf-holdings | C | D7 | `test_etf.py` | PORTED + TESTED ✓ |
| 13 | etf-info | M | D7 | `test_etf.py` | PORTED + TESTED ✓ |
| 14 | etf-monthly-stats | M | D7 | `test_etf.py` | PORTED + TESTED ✓ |
| 15 | exchange-rates | M | B5 | `test_cbc_exchange_rates.py` | PORTED + TESTED ✓ |
| 16 | exright-day-trading-indices | C | D3b | `test_history_exright_indices.py` | PORTED + TESTED ✓ — twtb4u sub-tool DEFERRED→P2c (chips dep.) |
| 17 | fmnptk-source | S | B3 | `test_stock_day.py`, `test_stock_day_avg.py`, `test_fmnptk.py`, `test_fmsrfk.py`, `test_fmtqik.py`, `test_mi_5mins_hist.py`, `test_bwibbu_d.py`, `test_twt49u.py` | PORTED + TESTED ✓ |
| 18 | fmsrfk-source | S | B3 | `test_stock_day.py`, `test_stock_day_avg.py`, `test_fmnptk.py`, `test_fmsrfk.py`, `test_fmtqik.py`, `test_mi_5mins_hist.py`, `test_bwibbu_d.py`, `test_twt49u.py` | PORTED + TESTED ✓ |
| 19 | fmtqik-source | S | B3 | `test_stock_day.py`, `test_stock_day_avg.py`, `test_fmnptk.py`, `test_fmsrfk.py`, `test_fmtqik.py`, `test_mi_5mins_hist.py`, `test_bwibbu_d.py`, `test_twt49u.py` | PORTED + TESTED ✓ |
| 20 | macro-exchange-rates | S | D8 | `test_macro_exchange_rates.py` | PORTED + TESTED ✓ |
| 21 | macro-ndc-indicators | M | D8 | `test_macro_ndc.py` | PORTED + TESTED ✓ |
| 22 | market-foreign | S | D4 | `test_market_simple.py` | PORTED + TESTED ✓ |
| 23 | market-indices | M | D4b | `test_market_indices.py` | PORTED + TESTED ✓ |
| 24 | market-snapshot | M | C1 | `test_market_snapshot.py` | PORTED + TESTED ✓ |
| 25 | market-statistics | M | D4b | `test_market_statistics.py` | PORTED + TESTED ✓ |
| 26 | market-turnover | S | D3 | `test_history_simple.py` | PORTED + TESTED ✓ |
| 27 | mi-5mins-source | S | B3 | `test_stock_day.py`, `test_stock_day_avg.py`, `test_fmnptk.py`, `test_fmsrfk.py`, `test_fmtqik.py`, `test_mi_5mins_hist.py`, `test_bwibbu_d.py`, `test_twt49u.py` | PORTED + TESTED ✓ |
| 28 | mi-index | M | B3b | `test_mi_index.py` | PORTED + TESTED ✓ |
| 29 | mops-client | M | B1 | `test_mops_client.py` | PORTED + TESTED ✓ |
| 30 | mops-dividend | M | D6 | `test_mops_dividend.py` | PORTED + TESTED ✓ |
| 31 | mops-financial-statements | M | B6 | `test_mops_financial_statements.py` | PORTED + TESTED ✓ |
| 32 | mops-financial-statements-tools | M | D6 | `test_mops_financial_statements.py` | PORTED + TESTED ✓ |
| 33 | mops-investor-conference | M | B6 | `test_mops_investor_conference.py` | PORTED + TESTED ✓ |
| 34 | mops-legacy | S | B1 | `test_mops_legacy.py` | PORTED + TESTED ✓ |
| 35 | mops-major-news | M | B6 | `test_mops_major_news.py` | PORTED + TESTED ✓ |
| 36 | mops-monthly-revenue | M | B6 | `test_mops_monthly_revenue.py` | PORTED + TESTED ✓ |
| 37 | mops-monthly-revenue-tools | M | D6 | `test_mops_monthly_revenue.py` | PORTED + TESTED ✓ |
| 38 | mops-t35sc09 | M | B6 | `test_mops_t35sc09.py` | PORTED + TESTED ✓ |
| 39 | mops-treasury-guarantees | M | D6 | `test_mops_treasury_guarantees.py` | PORTED + TESTED ✓ |
| 40 | ndc-indicators | M | B5 | `test_ndc_indicators.py` | PORTED + TESTED ✓ |
| 41 | otc-daily-close | M | D5 | `test_otc_daily_close.py` | PORTED + TESTED ✓ |
| 42 | otc-exright | M | D5 | `test_otc_exright.py` | PORTED + TESTED ✓ |
| 43 | otc-history | C | D5 | `test_otc_history.py` | PORTED + TESTED ✓ — institutional/flows sub-tools DEFERRED→P2c (chips deps.) |
| 44 | otc-index | S | D5 | `test_otc_index.py` | PORTED + TESTED ✓ |
| 45 | otc-odd-lot | S | D5 | `test_otc_odd_lot.py` | PORTED + TESTED ✓ |
| 46 | otc-trading-halt | M | D5 | `test_otc_trading_halt.py` | PORTED + TESTED ✓ |
| 47 | otc-valuation-holdings | M | D5 | `test_otc_valuation_holdings.py` | PORTED + TESTED ✓ |
| 48 | other-tools | S | D4 | `test_market_simple.py` | PORTED + TESTED ✓ |
| 49 | price-series | C | C2 | `test_price_series.py` | PORTED + TESTED ✓ |
| 50 | realtime-quote | M | B7 | `test_mis_stock_info.py` | PORTED + TESTED ✓ |
| 51 | sitca-client | C | B2 | `test_sitca_client.py` | PORTED + TESTED ✓ |
| 52 | stock-daily | S | D3 | `test_history_simple.py` | PORTED + TESTED ✓ |
| 53 | stock-daily-avg | S | D3 | `test_history_simple.py` | PORTED + TESTED ✓ |
| 54 | stock-daily-avg-source | S | B3 | `test_stock_day.py`, `test_stock_day_avg.py`, `test_fmnptk.py`, `test_fmsrfk.py`, `test_fmtqik.py`, `test_mi_5mins_hist.py`, `test_bwibbu_d.py`, `test_twt49u.py` | PORTED + TESTED ✓ |
| 55 | stock-daily-source | S | B3 | `test_stock_day.py`, `test_stock_day_avg.py`, `test_fmnptk.py`, `test_fmsrfk.py`, `test_fmtqik.py`, `test_mi_5mins_hist.py`, `test_bwibbu_d.py`, `test_twt49u.py` | PORTED + TESTED ✓ |
| 56 | stock-monthly-yearly-history | M | D3b | `test_history_monthly_yearly.py` | PORTED + TESTED ✓ |
| 57 | taiex-index-history | S | D3 | `test_history_simple.py` | PORTED + TESTED ✓ |
| 58 | tpex-daily-quotes | M | B4 | `test_daily_quotes.py`, `test_ex_daily_q.py`, `test_trading_stock.py`, `test_pe_qry_date.py`, `test_etf.py`, `test_insti_daily.py`, `test_insti_summary.py`, `test_institutional.py` | PORTED + TESTED ✓ |
| 59 | tpex-etf | M | B4 | `test_daily_quotes.py`, `test_ex_daily_q.py`, `test_trading_stock.py`, `test_pe_qry_date.py`, `test_etf.py`, `test_insti_daily.py`, `test_insti_summary.py`, `test_institutional.py` | PORTED + TESTED ✓ |
| 60 | tpex-ex-daily-q | M | B4 | `test_daily_quotes.py`, `test_ex_daily_q.py`, `test_trading_stock.py`, `test_pe_qry_date.py`, `test_etf.py`, `test_insti_daily.py`, `test_insti_summary.py`, `test_institutional.py` | PORTED + TESTED ✓ |
| 61 | tpex-pe-qry-date | S | B4 | `test_daily_quotes.py`, `test_ex_daily_q.py`, `test_trading_stock.py`, `test_pe_qry_date.py`, `test_etf.py`, `test_insti_daily.py`, `test_insti_summary.py`, `test_institutional.py` | PORTED + TESTED ✓ |
| 62 | tpex-trading-stock | M | B4 | `test_daily_quotes.py`, `test_ex_daily_q.py`, `test_trading_stock.py`, `test_pe_qry_date.py`, `test_etf.py`, `test_insti_daily.py`, `test_insti_summary.py`, `test_institutional.py` | PORTED + TESTED ✓ |
| 63 | trading-etf | S | D4 | `test_market_simple.py` | PORTED + TESTED ✓ |
| 64 | trading-market | C | D9 | `test_trading_market.py` | PORTED + TESTED ✓ |
| 65 | twt49u-source | S | B3 | `test_stock_day.py`, `test_stock_day_avg.py`, `test_fmnptk.py`, `test_fmsrfk.py`, `test_fmtqik.py`, `test_mi_5mins_hist.py`, `test_bwibbu_d.py`, `test_twt49u.py` | PORTED + TESTED ✓ |
| 66 | warrants | C | D9 | `test_warrants.py` | PORTED + TESTED ✓ |

## 4. Deferred sub-parts (→ P2c, recorded not dropped)

| Node | Deferred part | Reason |
|------|---------------|--------|
| `exright-day-trading-indices` | `twtb4u` (day_trading) sub-tool | chips dependency (`bawan.chips.*` node not in P2a) — plan decision #2 |
| `otc-history` | institutional/flows sub-tools | chips deps: `utils/institutional`, tpex `insti_daily`, `margin_balance` — plan decision #2 |
| D1 SIMPLE bundles | (see ledger D1 row) | bundled per D1-factory ruling; no dropped tools |

## 5. Ledger rulings (documented deviations)

A1-ruff · B2-ruff · B4-institutional · C1-register · D1-factory · D4-consolidation · D2-register-count · D5-otc-margin — full text in `../../../docs/design/2026-12-12-bawan-p2a-implementation-ledger.md`.

## 6. Caveats

- `wagui_wg_verify_citations` resolves citation paths relative to the store root; all refs (`TWSEMCPServer/...`, `maverick-mcp/...`) live at repo root, so full-mode verification reports `missing_file` — a path-base artifact, not a spec defect. Authoritative fidelity evidence is the per-group byte-level diff record in the ledger (refs unchanged since mining; `git status` of `TWSEMCPServer` clean throughout).
- Worker runIds that died mid-grounding were resumed or re-dispatched; no task was abandoned without a commit.

## 7. Commits

`5003c2f` D1 · `c2e6243` D2 · `5793433` market/trading · `ee5de7c`+`44ce815` mops · `581cd25` etf · `0669938`+`459fe6f` macro+wiring · `aea5550` realtime · `3d5da24` D5 otc · `3963768` D5 margin · history D3/D3b (see ledger).

**P2a: CLOSED.** Next: P2b derivatives.
