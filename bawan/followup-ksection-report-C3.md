# KF-C3 task report — port 6 K-section Group B list tools + 3 formatters → company/basic_info.py

Date: 2026-12-16. Task: closeout C / KF-C3 (impl-map `followup-ksection-impl-map.md`).
Contract: `followup-ksection-porting-contract.md`. Reference: `TWSEMCPServer/tools/company/basic_info.py` (read-only oracle).
Executor: orchestrator inline (native, user m10985 "顺序先 C 再 B"; sole writer). Gate opened by user m11313 "准进 KF-C3".

## Files created / modified
- `bawan/market_data/company/basic_info.py` (313 → 394 lines, +81) — three module-level formatters +
  `_COMPANY_NAME_HINT` (REF 19-46 → land 32-59); new `EXTRA_LIST_TOOLS: List[ListToolSpec]` container
  (KF-R1: new list, `P3E_LIST_TOOLS`/`P3E_COMPANY_TOOLS` untouched) with the 6 Group-B entries spliced
  contiguously (REF 57-98 → land 65-106); registration loop `for spec in EXTRA_LIST_TOOLS:
  create_list_tool(mcp, spec, _client)` appended after the two P3e loops (land 392-393).
- `tests/contract/test_company_basic_info.py` (+15/-3) — `EXPECTED_TOOLS` +6 Group-B names (12 → 18);
  `test_register_tools_registers_exactly_twelve` → `..._exactly_eighteen` (asserts
  `set(registered.tags) == EXPECTED_TOOLS`); module docstring updated (see Deviations).

## Commits
- `8d09b3c` (prerequisite, landed in KF-C2) — the 4 followup operational docs (contracts + impl-maps).
- `d1b7b65` KF-C3: port 6 K-section company list tools + 3 formatters into company/basic_info (Group B)
  — the contract-specified message (impl-map). Only these 2 files in the commit.

## The 6 ported entries (spec id | tool | endpoint | ref → landed, all byte-identical)
| # | spec id (all `status: confirmed`, KF-C1) | tool | endpoint | ref | landed |
|---|------------------------------------------|------|----------|-----|--------|
| 1 | bawan.marketdata.companies-with-ownership-changes | get_companies_with_ownership_changes | /opendata/t187ap24_L | 57-63 | 65-71 |
| 2 | bawan.marketdata.companies-ownership-changes-business-scope | get_companies_ownership_changes_business_scope | /opendata/t187ap26_L | 64-70 | 72-78 |
| 3 | bawan.marketdata.companies-ownership-changes-business-scope-trading | get_companies_ownership_changes_business_scope_trading | /opendata/t187ap27_L | 71-77 | 79-85 |
| 4 | bawan.marketdata.company-ceo-dual-role | get_company_ceo_dual_role | /opendata/t187ap33_L | 78-84 | 86-92 |
| 5 | bawan.marketdata.companies-cumulative-voting | get_companies_cumulative_voting | /opendata/t187ap34_L | 85-91 | 93-99 |
| 6 | bawan.marketdata.company-shareholder-proposal-exercise | get_company_shareholder_proposal_exercise | /opendata/t187ap35_L | 92-98 | 100-106 |

Ported formatters (KF-R4, verbatim): `_fmt_ownership_change` (REF 19-24 → land 32-37),
`_fmt_cumulative_voting` (REF 27-32 → land 40-45), `_fmt_proposal_exercise` (REF 35-43 → land 48-56),
`_COMPANY_NAME_HINT` (REF 46 → land 59).

## Gate output tails (rule 3/4 — pasted, re-run at report time)
### Fidelity §0 — whole-block + per-entry + per-formatter diffs (all re-run post-commit)
```
### Whole blocks
  formatters+hint: ref[19,46] -> land[32,59]: OK (identical)
  entries block: ref[57,98] -> land[65,106]: OK (identical)
### Per-entry (offset +8)
  t187ap24_L: ref[57,63] -> land[65,71]: OK (identical)
  t187ap26_L: ref[64,70] -> land[72,78]: OK (identical)
  t187ap27_L: ref[71,77] -> land[79,85]: OK (identical)
  t187ap33_L: ref[78,84] -> land[86,92]: OK (identical)
  t187ap34_L: ref[85,91] -> land[93,99]: OK (identical)
  t187ap35_L: ref[92,98] -> land[100,106]: OK (identical)
### Per-formatter (offset +13)
  _fmt_ownership_change: ref[19,24] -> land[32,37]: OK (identical)
  _fmt_cumulative_voting: ref[27,32] -> land[40,45]: OK (identical)
  _fmt_proposal_exercise: ref[35,43] -> land[48,56]: OK (identical)
  _COMPANY_NAME_HINT: ref[46,46] -> land[59,59]: OK (identical)
```
14/14 OK, zero MISMATCH. (Process note: the first re-run script had a broken end-line arithmetic in the
check helper and printed false MISMATCHes; corrected helper above is authoritative. The insertion itself
was done by script reading REF ranges directly, so byte-fidelity held from the start.)
### GATE 1 — scoped pytest
```
........................                                                 [100%]
24 passed in 12.02s
```
(24 = test-function count; 12→18 is the TOOL count inside `EXPECTED_TOOLS`, not a fn count. This file has
no `len(cap.tools)` / group-tag-count assertion, unlike test_trading_market.py. New *behaviour* fns are
KF-C4; KF-C2 precedent also added only renamed registration assertions.)
### GATE 2 — lint-imports
```
Bawan screening core never imports other domains KEPT
Research layers are forward-only KEPT
The research core never imports domains KEPT
Research service and tools never import other domains KEPT

Contracts: 11 kept, 0 broken.
```
### GATE 3 — scoped ruff (2 touched files)
```
bawan/market_data/company/basic_info.py:3:1: UP035 `typing.List` is deprecated, use `list` instead
bawan/market_data/company/basic_info.py:3:1: I001 [*] Import block is un-sorted or un-formatted
bawan/market_data/company/basic_info.py:13:17: UP006 [*] Use `list` instead of `List` for type annotation
bawan/market_data/company/basic_info.py:24:20: UP006 [*] Use `list` instead of `List` for type annotation
bawan/market_data/company/basic_info.py:64:19: UP006 [*] Use `list` instead of `List` for type annotation
bawan/market_data/company/basic_info.py:109:42: UP045 [*] Use `X | None` for type annotations
tests/contract/test_company_basic_info.py:14:1: I001 [*] Import block is un-sorted or un-formatted
Found 7 errors.
```
Baseline (HEAD~1, verified via `git stash`) = 6 errors; after = 7 → **exactly one new: :64:19 UP006**
(`EXTRA_LIST_TOOLS: List[ListToolSpec]`). `:31:42 UP045` and `test:12:1 I001` are the *same*
pre-existing errors, line-shifted (+78 / +2) by the insertion — not new.
**Disposition (contract §6 rule 4 — fix introduced, tolerate inherited): no fix applied.** The new UP006
is the same rule as the two pre-existing `List[` lines (:13 P3E_LIST_TOOLS, :24 P3E_COMPANY_TOOLS) and
is **deliberately kept as `List[`** because:
- the reference itself uses `List[ListToolSpec]` (`SIMPLE_LIST_TOOLS: List[ListToolSpec]`, REF:49) with
  `from typing import List, Optional` (REF:3);
- KF-C2 precedent: `trading/market.py:48` `EXTRA_LIST_TOOLS: List[ListToolSpec]` shipped with the same
  UP006 accepted (C2 report GATE 3 disposition; market.py carries 2 UP006 today);
- the entire bawan codebase uses the `typing` generics; ruff is not an enforced gate here
  (`pyproject.toml [tool.ruff]` sets only `line-length = 100` + `target-version = "py312"`, no
  `[tool.ruff.lint]` select, no ruff CI). Converting :64 to `list[` would make it the lone outlier vs
  reference + all siblings.
→ Net new lint debt beyond the pervasive inherited `typing.List` style: **zero**.

## Deviations (with contract §)
1. **Test-file module docstring updated** (same deviation class as KF-C2 §1). The stale "remaining bundle
   entries stay unported" sentence became false once the 6 Group-B entries landed; rewritten to state six
   custom tools + three P3e company entries + six K-section Group-B entries are ported (six into
   `EXTRA_LIST_TOOLS`), rest unported per P2a conflict #1. No behavioural impact (24 passed after).
2. **Contiguous splice into a new container** — the 6 ref entries are contiguous in the reference
   (57-98) but must not extend `P3E_COMPANY_TOOLS` (KF-R1). They land in the new `EXTRA_LIST_TOOLS`;
   per-entry content byte-identical (verified above). KF-R1 design, not a fidelity deviation.
3. **Ledger deferred to KF-C5** per impl-map ("ledger rows" is a C5 deliverable). No ledger file written
   in C3. (Note: `stock/bawan/` ledgers are plain-file — not under git; only `bawan-mcp/` is.)

## Open questions / carried to next tasks
- Tool-count probe (167 → 182) is KF-C5's gate. After C2+C3 the company group registers 18 (verified by
  the passing `EXPECTED_TOOLS` set assertion) and market registers 19.
- KF-C4 (behaviour tests, ~15-25 fns via `scripted_server` + `create_list_tool`: render/empty/filter/
  paging per tool; template `tests/contract/test_company_basic_info.py:331+`) is unblocked; then KF-C5
  close (build_server zero-warning, global tool-count probe, ledger rows, FEATURE-MAP, full gate).
- No STOP conditions triggered (impl-map rule 6): reference/contract agreed, all cited ranges matched,
  no spec-id collision, all in-scope gates green.