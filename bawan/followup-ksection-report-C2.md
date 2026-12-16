# KF-C2 task report — port 9 K-section Group A list tools → trading/market.py

Date: 2026-12-16. Task: closeout C / KF-C2 (impl-map `followup-ksection-impl-map.md:97`).
Contract: `followup-ksection-porting-contract.md`. Reference: `TWSEMCPServer/tools/trading/market.py`.
Executor: orchestrator inline (native, user m10985 "顺序先 C 再 B"; sole writer).

## Files created / modified
- `bawan/market_data/trading/market.py` — new `EXTRA_LIST_TOOLS: List[ListToolSpec]` container (line 48) with the 9 Group A entries spliced contiguously at lines 49-108; registration loop extended to consume it alongside `P3E_LIST_TOOLS`. `P3E_LIST_TOOLS` untouched (KF-R1: never append to it).
- `tests/contract/test_trading_market.py` — `_tools()` count `10 → 19`; `test_register_tools_registers_exactly_ten → _exactly_nineteen`; registration set + 9 K-section names; group-tag count `14 → 23` (19 market + 4 warrants); module docstring updated (see Deviations).

## Commits
- `8d09b3c` followup: add K-section + integration porting contracts & impl-maps (prerequisite — the 4 followup operational docs were untracked; all prior phases track their impl-map/contract).
- `dab975a` KF-C2: port 9 K-section TWSE openapi list tools into trading/market (Group A) — the contract-specified message (impl-map:97).

## The 9 ported entries (ref range → landed range, all byte-identical)
| # | spec id | tool | endpoint | ref | landed |
|---|---------|------|----------|-----|--------|
| 1 | bawan.marketdata.stocks-no-price-change-first-five-days | get_stocks_no_price_change_first_five_days | /exchangeReport/TWT88U | 18-24 | 49-55 |
| 2 | bawan.marketdata.suspended-day-trading-history | get_suspended_day_trading_history | /exchangeReport/TWTBAU2 | 39-45 | 56-62 |
| 3 | bawan.marketdata.cross-market-trading-info | get_cross_market_trading_info | /exchangeReport/MI_INDEX4 | 46-51 | 63-68 |
| 4 | bawan.marketdata.odd-lot-trading-quotes | get_odd_lot_trading_quotes | /exchangeReport/TWT53U | 52-58 | 69-75 |
| 5 | bawan.marketdata.suspended-trading-stocks | get_suspended_trading_stocks | /exchangeReport/TWTAWU | 59-65 | 76-82 |
| 6 | bawan.marketdata.block-trades-monthly | get_block_trades_monthly | — | 79-84 | 83-88 |
| 7 | bawan.marketdata.block-trades-yearly | get_block_trades_yearly | — | 85-90 | 89-94 |
| 8 | bawan.marketdata.first-listed-foreign-stocks-daily | get_first_listed_foreign_stocks_daily | /exchangeReport/STOCK_FIRST | 91-97 | 95-101 |
| 9 | bawan.marketdata.stock-price-changes | get_stock_price_changes | /exchangeReport/TWT84U | 105-111 | 102-108 |

## Gate output tails (rule 3/4 — pasted)
### Fidelity §0 — concatenated diff (ref entries vs landed 49-108)
```
CONCAT: EMPTY (byte-identical)
```
### Fidelity §0 — per-entry diffs
```
  ref[18,24]   -> landed[49,55]:  OK (identical)
  ref[39,45]   -> landed[56,62]:  OK (identical)
  ref[46,51]   -> landed[63,68]:  OK (identical)
  ref[52,58]   -> landed[69,75]:  OK (identical)
  ref[59,65]   -> landed[76,82]:  OK (identical)
  ref[79,84]   -> landed[83,88]:  OK (identical)
  ref[85,90]   -> landed[89,94]:  OK (identical)
  ref[91,97]   -> landed[95,101]: OK (identical)
  ref[105,111] -> landed[102,108]: OK (identical)
```
### GATE 1 — scoped pytest
```
............................                                             [100%]
28 passed in 13.57s
```
(10→19 is the TOOL count asserted inside `_tools()`, not a test-function count; the 9 new
registration assertions live inside the existing count tests. New *behaviour* fns are KF-C4.)
### GATE 2 — lint-imports
```
Research service and tools never import other domains KEPT

Contracts: 11 kept, 0 broken.
```
### GATE 3 — scoped ruff (2 touched files)
```
bawan/market_data/trading/market.py:3:1: UP035 `typing.List` is deprecated, use `list` instead
bawan/market_data/trading/market.py:3:1: I001 [*] Import block is un-sorted or un-formatted
bawan/market_data/trading/market.py:13:17: UP006 [*] Use `list` instead of `List` for type annotation
bawan/market_data/trading/market.py:48:19: UP006 [*] Use `list` instead of `List` for type annotation
bawan/market_data/trading/market.py:112:42: UP045 [*] Use `X | None` for type annotations
tests/contract/test_trading_market.py:15:1: I001 [*] Import block is un-sorted or un-formatted
Found 6 errors.
```
**Disposition (contract §6 rule 4 — fix introduced, tolerate inherited): no fix applied.**
5 of 6 are pre-existing (market.py:3 UP035+I001, :13 UP006 P3E_LIST_TOOLS, :112 UP045
`Optional[TWSEAPIClient]`, test:15 I001 — none on lines KF-C2 touched). The 6th, market.py:48
UP006 (`EXTRA_LIST_TOOLS: List[ListToolSpec]`), is the only annotation KF-C2 introduced, and it is
**deliberately kept as `List[`** because:
- the reference uses `List[ListToolSpec]` (`SIMPLE_LIST_TOOLS: List[ListToolSpec]`, REF:17) with
  `from typing import List, Optional` (REF:3);
- the entire bawan codebase uses the `typing` generics — `bawan/market_data/company/basic_info.py:13`
  `P3E_LIST_TOOLS: List[ListToolSpec]`, `:24`, `company/listing.py:65` `LISTING_TOOLS: List[ListToolSpec]`,
  `etf/monthly_stats.py`, `etf/info.py`, `etf/holdings.py` all `List[`/`Dict[`/`Optional`;
- untouched siblings carry the identical inherited pattern — `basic_info.py` ruff → 5 errors
  (UP035/I001/UP006×2/UP045), `listing.py` → 4 errors (same);
- ruff is not an enforced gate here: `pyproject.toml [tool.ruff]` (line 172) sets only
  `line-length = 100` + `target-version = "py312"`, no `[tool.ruff.lint]` select; no Makefile/justfile/
  `.github` ruff CI. "Fixing" line 48 to `list[` would make it the lone outlier vs reference + all siblings.
→ Net new lint debt: **zero** beyond the pervasive inherited `typing.List` style.

## Deviations (with contract §)
1. **Test-file module docstring updated** (impl-map §5 did not enumerate it). The prior last sentence —
   "the remaining bundle entries are covered by no spec node (impl-map Conflict #1) and stay unported" —
   became factually stale once 9 bundle entries were ported. Rewritten to state the six custom tools +
   four P3e entries + nine K-section Group A entries are ported into `EXTRA_LIST_TOOLS`, and only the
   block-daily entry (BFIAUU_d, `get_block_trades_daily`) remains unported, excluded by KF-R2. Benign
   hygiene edit in a file KF-C2 already modifies; no behavioural/test impact (28 passed after).
2. **Prerequisite commit of the 4 followup operational docs** (`8d09b3c`). They were untracked; every
   prior phase tracks its impl-map/contract (`git ls-files bawan/*.md` → p3a…p4e + reports). Committed
   ahead of the code so the contract the task executes against is itself version-controlled.
3. **Contiguous splice into a new container** — the 9 ref entries are non-contiguous in the reference
   (runs 18-24, 39-65, 79-97, 105-111, with non-Group-A entries in the gaps). They are spliced
   contiguously (49-108) into the KF-R1-mandated new `EXTRA_LIST_TOOLS`; per-entry content is
   byte-identical (verified above). The ref gaps were not carried over (out of Group-A scope). This is
   the KF-R1 design, not a fidelity deviation.
4. **Ledger deferred to KF-C5** per impl-map:100 ("ledger rows" is a C5 deliverable). No ledger file
   written in C2. (Note: `stock/bawan/` ledgers are plain-file — not under git; only `bawan-mcp/` is.)

## Open questions / carried to next tasks
- Tool-count probe (167→182) is KF-C5's gate; after C2 the market group registers 19 (verified by the
  passing count test). C3 adds 6 company tools (12→18), then C5 probes the global total.
- KF-C3 (Group B 6 entries + `_fmt_ownership_change`/`_fmt_cumulative_voting`/`_fmt_proposal_exercise`
  + `_COMPANY_NAME_HINT` → `company/basic_info.py` `EXTRA_LIST_TOOLS`) is unblocked; C2 and C3 are
  disjoint files and could run in parallel, but user order is sequential C-then-B with C2→C3→C4→C5.
- No STOP conditions triggered (impl-map rule 6): reference/contract agreed, all cited ranges matched,
  no spec-id collision, all in-scope gates green.
