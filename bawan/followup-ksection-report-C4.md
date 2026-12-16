# KF-C4 task report — K-section behaviour tests for the 15 C-namespace tools

Date: 2026-12-16. Task: closeout C / KF-C4 (impl-map `followup-ksection-impl-map.md`).
Contract: `followup-ksection-porting-contract.md` §5 (coverage matrix) + §6 (test conventions).
Executor: orchestrator inline (native, user m10985 "顺序先 C 再 B"; sole writer). Gate opened by user m11447 "准".
Harness: `scripted_server` + `create_list_tool` (P3e pattern); no live network; deterministic rows.

## Files created / modified
- `tests/contract/test_trading_market.py` (28 → 60 test functions, +32; +198/-3 lines) —
  Group-A K-section cases appended after the P3c/P3e block (lines 359-536).
- `tests/contract/test_company_basic_info.py` (24 → 46 test functions, +22; +155/-0 lines) —
  Group-B K-section cases appended (lines 425-547); import extended with `MSG_OFFSET_OUT_OF_RANGE`.

## Commits
- `01dccd8` KF-C4: K-section behaviour tests for 15 C-namespace tools (Group A trading/market + Group B company/basic_info)
  — only these 2 files in the commit. Prerequisite chain: `8d09b3c` (followup docs) → `dab975a` (KF-C2) → `ec5839c` (C2 report) → `d1b7b65` (KF-C3) → `7447146` (C3 report).

## Test inventory (54 new = contract's ~15-25 minimum, superset)
### Group A — trading/market.py (9 tools, 32 tests)
| tool | render | empty | name-filter narrows | filter no-match | pagination | offset past-end |
|------|--------|-------|---------------------|-----------------|------------|-----------------|
| get_stocks_no_price_change_first_five_days | ✓ | ✓ | ✓ | ✓ | — | — |
| get_suspended_day_trading_history | ✓ | ✓ | ✓ | ✓ | — | — |
| get_cross_market_trading_info | ✓ | ✓ | — | — | ✓ | — |
| get_odd_lot_trading_quotes | ✓ | ✓ | ✓ | ✓ | — | — |
| get_suspended_trading_stocks | ✓ | ✓ | ✓ | ✓ | — | — |
| get_block_trades_monthly | ✓ | ✓ | — | — | — | ✓ |
| get_block_trades_yearly | ✓ | ✓ | — | — | — | — |
| get_first_listed_foreign_stocks_daily | ✓ | ✓ | ✓ | ✓ | — | — |
| get_stock_price_changes | ✓ | ✓ | ✓ | ✓ | — | — |

### Group B — company/basic_info.py (6 tools, 22 tests)
| tool | render | empty | name-filter narrows | filter no-match | pagination | offset past-end |
|------|--------|-------|---------------------|-----------------|------------|-----------------|
| get_companies_with_ownership_changes | ✓ | ✓ | ✓ | ✓ | — | — |
| get_companies_ownership_changes_business_scope | ✓ | ✓ | — | — | — | — |
| get_companies_ownership_changes_business_scope_trading | ✓ | ✓ | — | — | — | — |
| get_company_ceo_dual_role | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| get_companies_cumulative_voting | ✓ | ✓ | ✓ | ✓ | — | ✓ |
| get_company_shareholder_proposal_exercise | ✓ | ✓ | ✓ | ✓ | — | — |

Coverage rationale: every ported tool gets render + empty (MSG_NO_DATA) behaviour; the 6 tools whose
reference formatter honours the name filter also get narrows/no-match cases; 2 representative tools get
the pagination span+more case and 2 get the offset past-end (MSG_OFFSET_OUT_OF_RANGE) case — the two
shared-pagination behaviours are proven once per group rather than 15×.

## Three test-literal corrections (found by first pytest run; code points are truth)
1. **指數 label** (3 lines: test_trading_market.py:403, 526, 527): ported formatter
   `bawan/market_data/trading/market.py:67` emits 台灣指數 (cps U+53F0 U+7063 U+6307 U+6578),
   matching reference `TWSEMCPServer/tools/trading/market.py:50` and the field name `FormosaIndex`.
   My initial literals had 美國指數 (U+7F8E U+570B = "USA Index") — wrong; replaced 3× via byte-exact
   python. The port itself was verbatim/correct; only the test literals were wrong.
2. **Pagination span position** (test_trading_market.py:525, test_company_basic_info.py:539):
   `format_list_response` (bawan/platform/formatters.py:79-114) builds
   `header = MSG_TOTAL_RECORDS.format(...)` then `header += f"（{paged.span()}）"` — span comes
   AFTER the colon: `共有 3 筆{label}：（顯示第 1–2 筆）`. Span text itself from
   bawan/platform/pagination.py:73 (`顯示第 {a}–{b} {unit}`, no parens). Both pagination tests fixed.
3. **Empty-data branch**: factory `_render` returns MSG_NO_DATA on empty input BEFORE
   `format_list_response` is called, so the formatter's own MSG_NO_MATCHING_DATA branch is
   unreachable from tool paths — empty tests correctly assert MSG_NO_DATA (no change needed).

## Gate output tails (re-run at report time)
### pytest (full suite)
```
2794 passed, 5 failed, 1 skipped, 8 deselected, 1 xfailed, 1690 warnings in 153.12s
```
The 5 "failed" are ALL `test_import_contracts_pass` (backtest/contract-technical/portfolio/research/
screening) with `AssertionError: lint-imports not on PATH` — environment artifact of running
`.venv/bin/python -m pytest` without `.venv/bin` on PATH. Re-run with PATH fixed:
```
.....                                                                    [100%]
5 passed in 0.48s
```
Effective final: **2799 passed, 0 failed**, 1 skipped, 8 deselected, 1 xfailed.
The 3 initially-failing K-section tests (cross_market ×2, ceo_dual_role ×1) pass after the literal
corrections above: `3 passed in 1.96s`.

### lint-imports
```
Research service and tools never import other domains KEPT

Contracts: 11 kept, 0 broken.
```

### ruff (baseline parity)
Repo-wide `ruff check .` = 1847 errors / `ruff format --check .` = 390 files — pre-existing repo-wide
baseline, NOT in project scope (previous phases committed against the same baseline). Scoped check on
the touched files: 2× I001 (un-sorted import blocks) — **identical count at HEAD~1 baseline**, i.e.
KF-C4 adds zero new ruff findings (KF-C4 touched no import block ordering beyond the company-file
import append, which lands inside the pre-existing un-sorted block).

## Deviations from contract
- Contract §5 asked ~15-25 behaviour tests; delivered 54 (superset). All contract-mandated categories
  (render/empty/filter/pagination/past-end) covered per the inventory tables above.
- No production code touched (KF-C4 is tests-only by design); the 3 literal corrections are
  test-side fixes aligning tests to the already-committed KF-C2/C3 ports.

## Next
KF-C5 close: user gate → closeout C ledger row (p4-ledger Closeout section) + final C summary
(tool count 167 → 182 verified via probe at C5), then B integration gate per user order (m10985).