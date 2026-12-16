# KF-C5 task report — K-section close: tool-count probe, FEATURE-MAP mark, full gate

Date: 2026-12-16. Task: closeout C / KF-C5 (impl-map `followup-ksection-impl-map.md:100`).
Executor: orchestrator inline (native, user m10985 "顺序先 C 再 B"; sole writer). Gate opened by user m11677 "進行 KF-C5".

## 1. Tool-count probe — 167 → 182 ✓, build_server() zero-warning ✓
Probe: `uv run python` — `build_server()` with a WARNING-level logging capture, then
`len(await mcp.list_tools())` (P3b contract :237 probe pattern).

```
build_server warnings: 0
total tools: 182
K15 missing: none — all 15 registered
research tools: ['research_analyze_company', 'research_analyze_sentiment', 'research_run_comprehensive']
```

### The 15 registered K-section tools (authoritative names from EXTRA_LIST_TOOLS)
Group A — `bawan/market_data/trading/market.py:48` `EXTRA_LIST_TOOLS` (9):
| tool | endpoint |
|------|----------|
| get_stocks_no_price_change_first_five_days | /exchangeReport/TWT88U |
| get_suspended_day_trading_history | /exchangeReport/TWTBAU2 |
| get_cross_market_trading_info | /exchangeReport/MI_INDEX4 |
| get_odd_lot_trading_quotes | /exchangeReport/TWT53U |
| get_suspended_trading_stocks | /exchangeReport/TWTAWU |
| get_block_trades_monthly | /block/BFIAUU_m |
| get_block_trades_yearly | /block/BFIAUU_y |
| get_first_listed_foreign_stocks_daily | /exchangeReport/STOCK_FIRST |
| get_stock_price_changes | /exchangeReport/TWT84U |

Group B — `bawan/market_data/company/basic_info.py:64` `EXTRA_LIST_TOOLS` (6):
| tool | endpoint |
|------|----------|
| get_companies_with_ownership_changes | /opendata/t187ap24_L |
| get_companies_ownership_changes_business_scope | /opendata/t187ap26_L |
| get_companies_ownership_changes_business_scope_trading | /opendata/t187ap27_L |
| get_company_ceo_dual_role | /opendata/t187ap33_L |
| get_companies_cumulative_voting | /opendata/t187ap34_L |
| get_company_shareholder_proposal_exercise | /opendata/t187ap35_L |

Count math: 167 (P4 close, research extra installed) + 15 = **182** ✓.

### Probe correction note (fidelity record)
The first probe run used two names derived from KF-C4 test *function* names
(`get_first_five_no_change_stocks`, `get_suspension_history`) which are NOT the registered tool
names; the authoritative names are `get_stocks_no_price_change_first_five_days` and
`get_suspended_day_trading_history` (verified against the EXTRA_LIST_TOOLS specs and the test
call-sites). The C4 report's inventory table carried the same two wrong names — corrected there
(report commit amended 35e4c21 → **ae58544**). Test code itself was always correct (tests call the
real names; that is why they passed). No production code was affected.

## 2. FEATURE-MAP K-section mark ✓
`stock/bawan/FEATURE-MAP.md` §K (:151-155): appended a 移植狀態 blockquote recording the 15-tool
port (9 trading.market + 6 company.basic-info, per-module EXTRA_LIST_TOOLS containers), the scope
ruling (design doc, m10825「2」, excluding /block/BFIAUU_d get_block_trades_daily), the 54-test
verification, the 167→182 count, and the explicit note that the remaining K-section families
(新聞/ESG/上市作業/股息/權證/IEL/法說會/上櫃估值/市場快照) stay unported for later phases.

## 3. Full gate (impl-map :100 — `uv run pytest -q` 0 failed) ✓
```
2799 passed, 1 skipped, 8 deselected, 1 xfailed, 1690 warnings in 154.88s (0:02:34)
exit=0
```
`uv run` puts `.venv/bin` on PATH, so the 5 `test_import_contracts_pass` PATH artifacts from the
KF-C4 session do not occur. lint-imports standalone: `Contracts: 11 kept, 0 broken.`

## 4. Ledger row ✓
`stock/bawan/2026-12-15-bawan-p4-ledger.md` — new "Closeout C — K-section 15 支擴充（2026-12-16）"
section appended after Closeout A (KF-C1→C5 chain, commits, gates, residual = B only).

## C phase — full chain summary
| task | deliverable | commit(s) |
|------|-------------|-----------|
| KF-C1 | 15 single-tool spec nodes (bawan.marketdata.* namespace, template = suspended-day-trading-announcement); citations 15/15 verified (passRate 1.0); human confirm gate (user m11118「准進 KF-C2」) | store specs (non-git) |
| KF-C2 | Group A 9 tools → trading/market.py EXTRA_LIST_TOOLS (new list per KF-R1; P3E lists untouched) | dab975a + report ec5839c |
| KF-C3 | Group B 6 tools + 3 verbatim formatters + _COMPANY_NAME_HINT → company/basic_info.py EXTRA_LIST_TOOLS | d1b7b65 + report 7447146 |
| KF-C4 | 54 behaviour tests (market 28→60, company 24→46); 3 test-literal corrections (美國指數 codepoints, span position) | 01dccd8 + report ae58544 |
| KF-C5 | probe 182/zero-warning, FEATURE-MAP mark, ledger row, full gate green | this commit |

Docs prerequisite: 8d09b3c (contracts + impl-maps for B and C).

## Next
**B — Integration gate** (live adapters, 10 source families + FinMind/Anue; `integration` pytest
marker, opt-in, network-hermetic offline suite unaffected) per user order m10985「顺序先 C 再 B」.
Trio on disk: `bawan-mcp/bawan/followup-integration-{impl-map,porting-contract}.md`. Gate to be
opened by the user before B execution starts.