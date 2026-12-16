# Closeout follow-up — K-section impl-map (15 never-spec'd TWSE openapi list tools)

Date: 2026-12-15. Design: `bawan/2026-12-15-bawan-integration-ksection-design.md` §2 (user-approved
m10857). Contract: `bawan/followup-ksection-porting-contract.md` (operational rules — this file
carries rulings/rationale; the contract carries tables/specs workers execute against).
This is the **C** workstream of the closeout follow-up. **Independent of B** (integration gate,
`bawan/followup-integration-*.md`) — disjoint files, no shared state; may run in parallel or in
either order. Recommended first (pure-additive, low risk, spec-first).

Provenance: these 15 are `ListToolSpec` table items in the reference TWSE tree that were **never
spec'd and never ported** — explicitly deferred by P3e ruling R1 (`bawan/p3e-impl-map.md:16-21`:
"只 copy 指定項進新列表、勿 wholesale-copy 原表、勿動 P3E_LIST_TOOLS"). FEATURE-MAP K 節
(`bawan/FEATURE-MAP.md:151,157-166`) says 「全部保留」/「twsemcp 全部 272 支」; this closes the
15-tool residual so K-section coverage is complete.

## Rulings

### KF-R1 — New spec list per module; never touch `P3E_LIST_TOOLS`

Following the P3e R1 precedent, the 15 entries land in a **new** list per module, not appended to
the existing `P3E_LIST_TOOLS`. Suggested name `EXTRA_LIST_TOOLS` (builder may rename; must not
collide with `P3E_LIST_TOOLS`/`P3E_COMPANY_TOOLS`). Landing:
- Group A (9) → `bawan/market_data/trading/market.py` — new list + one
  `for spec in EXTRA_LIST_TOOLS: create_list_tool(mcp, spec, _client)` loop beside the existing
  P3e loop (market.py currently ends with `for spec in P3E_LIST_TOOLS: create_list_tool(...)`).
- Group B (6) → `bawan/market_data/company/basic_info.py` — new list + loop beside the two
  existing P3e loops.

### KF-R2 — Keep exactly 15; exclude `/block/BFIAUU_d`

`get_block_trades_daily` (`/block/BFIAUU_d`, reference `tools/trading/market.py` endpoint line 73)
is the 16th item in the reference `SIMPLE_LIST_TOOLS` but is **not** among the 15 the user selected
(m10825 「2」). Excluded (design §2.3 decision b). bawan `chips/block_trades_detail.py` already
covers the daily block-trade **website** feed (different endpoint), so adding `BFIAUU_d` would
conflate two sources. Any future inclusion is a separate decision.

### KF-R3 — Per-tool spec nodes (15); id + body template

One `requirement` node per tool (design §2.3 decision c). Node id scheme (matches the 77 existing
`bawan.marketdata.*` ids): **`bawan.marketdata.<tool-name minus the `get_` prefix, kebab-case>`**.
Frontmatter + EARS body follow `bawan.marketdata.suspended-day-trading-announcement` exactly
(the P3e gap-fill template): `type: requirement`, `ears: event`, `nature: business`,
`origin: explicit`, `confidence: 0.85`, `sources:` with `path/startLine/endLine/digest/certainty:
static`, `review:` create-entry. The EARS body is one WHEN/SHALL sentence naming the endpoint,
the optional name filter, paging, the per-row format, and the empty-data message; close with
`Source block: ListToolSpec entry at <file>:<range>.` Spec authors MUST verify no id collision
before upsert (all 15 are new — two independent greps confirmed zero existing nodes).

### KF-R4 — 3 formatters + `_COMPANY_NAME_HINT` port verbatim into basic_info.py

`_fmt_ownership_change` (ref `tools/company/basic_info.py:19-25`), `_fmt_cumulative_voting`
(:27-33), `_fmt_proposal_exercise` (:35-43), `_COMPANY_NAME_HINT` (:46). Used by Group-B entries
(#10, #13, #14, #15). bawan's `basic_info.py` already imports `truncate` from
`...platform.formatters` (needed by `_fmt_ownership_change`/`_fmt_proposal_exercise`) — verified
present, no import change. Port byte-verbatim; fidelity diff per contract §0.

### KF-R5 — No new source modules, no factory/client change

All 15 are `ListToolSpec` drop-ins via the existing `create_list_tool` factory
(`bawan/platform/factory.py`). bawan `TWSEAPIClient.BASE_URL` is identical to the reference
(`https://openapi.twse.com.tw/v1`) and `fetch_data` is base-relative → plumbing is 100% reuse.
Zero new parsers, zero scraping, zero session/state. This is the recon finding that makes the
whole workstream ~1 day: 15/15 SIMPLE (design §2.1).

## Node map (15 nodes, all new)

| # | spec node id | tool name | endpoint | filter | group | landing module |
|---|---|---|---|---|---|---|
| 1 | bawan.marketdata.stocks-no-price-change-first-five-days | get_stocks_no_price_change_first_five_days | /exchangeReport/TWT88U | Name | A | trading/market.py |
| 2 | bawan.marketdata.suspended-day-trading-history | get_suspended_day_trading_history | /exchangeReport/TWTBAU2 | Name | A | trading/market.py |
| 3 | bawan.marketdata.cross-market-trading-info | get_cross_market_trading_info | /exchangeReport/MI_INDEX4 | — | A | trading/market.py |
| 4 | bawan.marketdata.odd-lot-trading-quotes | get_odd_lot_trading_quotes | /exchangeReport/TWT53U | Name | A | trading/market.py |
| 5 | bawan.marketdata.suspended-trading-stocks | get_suspended_trading_stocks | /exchangeReport/TWTAWU | Name | A | trading/market.py |
| 6 | bawan.marketdata.block-trades-monthly | get_block_trades_monthly | /block/BFIAUU_m | — | A | trading/market.py |
| 7 | bawan.marketdata.block-trades-yearly | get_block_trades_yearly | /block/BFIAUU_y | — | A | trading/market.py |
| 8 | bawan.marketdata.first-listed-foreign-stocks-daily | get_first_listed_foreign_stocks_daily | /exchangeReport/STOCK_FIRST | Name | A | trading/market.py |
| 9 | bawan.marketdata.stock-price-changes | get_stock_price_changes | /exchangeReport/TWT84U | Name | A | trading/market.py |
| 10 | bawan.marketdata.companies-with-ownership-changes | get_companies_with_ownership_changes | /opendata/t187ap24_L | 公司名稱 | B | company/basic_info.py |
| 11 | bawan.marketdata.companies-ownership-changes-business-scope | get_companies_ownership_changes_business_scope | /opendata/t187ap26_L | — | B | company/basic_info.py |
| 12 | bawan.marketdata.companies-ownership-changes-business-scope-trading | get_companies_ownership_changes_business_scope_trading | /opendata/t187ap27_L | — | B | company/basic_info.py |
| 13 | bawan.marketdata.company-ceo-dual-role | get_company_ceo_dual_role | /opendata/t187ap33_L | 公司名稱 | B | company/basic_info.py |
| 14 | bawan.marketdata.companies-cumulative-voting | get_companies_cumulative_voting | /opendata/t187ap34_L | 公司名稱 | B | company/basic_info.py |
| 15 | bawan.marketdata.company-shareholder-proposal-exercise | get_company_shareholder_proposal_exercise | /opendata/t187ap35_L | 公司名稱 | B | company/basic_info.py |

Reference source anchors (endpoint lines, for citation + fidelity diff):
- Group A → `TWSEMCPServer/tools/trading/market.py`: TWT88U:19, TWTBAU2:40, MI_INDEX4:47,
  TWT53U:53, TWTAWU:60, BFIAUU_m:80, BFIAUU_y:86, STOCK_FIRST:92, TWT84U:106. Each entry spans
  its `ListToolSpec(` line through its closing `),`.
- Group B → `TWSEMCPServer/tools/company/basic_info.py`: t187ap24_L:58, t187ap26_L:65,
  t187ap27_L:72, t187ap33_L:79, t187ap34_L:86, t187ap35_L:93; formatters :19-43, hint :46.

## Task split (one task = one commit; spec-first gate between C1 and C2)

| task | scope | tests | commit message |
|---|---|---|---|
| **KF-C1** | Spec-author the 15 nodes (exact ranges + computed sha256 digests + EARS body per KF-R3); status `draft`; run `verify_citations` → all pass. **No code.** Human reviews + confirms before C2. | (store-only; `verify_citations` 15/15) | — (store writes, no git commit) |
| **KF-C2** | Port Group A 9 entries → `EXTRA_LIST_TOOLS` in `trading/market.py` + register loop; extend registration tests | `tests/contract/test_trading_market.py` (10→19) | `KF-C2: port 9 K-section TWSE openapi list tools into trading/market (Group A)` |
| **KF-C3** | Port 3 formatters + `_COMPANY_NAME_HINT` + Group B 6 entries → `EXTRA_LIST_TOOLS` in `company/basic_info.py` + register loop; extend registration tests | `tests/contract/test_company_basic_info.py` (12→18) | `KF-C3: port 6 K-section company list tools + 3 formatters into company/basic_info (Group B)` |
| **KF-C4** | ~15 behaviour tests (render + empty + name-filter/no-match + paging) per contract §5 | `tests/contract/test_trading_market.py`, `test_company_basic_info.py` | `KF-C4: K-section list-tool behaviour tests (render/empty/filter/paging)` |
| **KF-C5** | Close: `build_server()` zero-warning + tool-count probe 167→182; ledger rows; FEATURE-MAP K-section mark; full gate | full `uv run pytest -q` 0 failed | `KF-C5: K-section close — tool count, ledger, FEATURE-MAP, full gate green` |

## Dependency analysis

```
KF-C1 (15 spec nodes, digest+EARS) ──[human confirm]──┬─> KF-C2 (Group A market.py) ─┐
                                                       └─> KF-C3 (Group B basic_info.py + formatters) ─┬─> KF-C4 (behaviour tests) ─> KF-C5 (close)
                                                                                                        ┘
```
- C2/C3 touch disjoint files → could parallelise, but commits stay sequential (single repo).
- C4 needs C2+C3 (tests reference the new lists). C5 needs all.
- The human-confirm gate sits between C1 and C2 (spec-first discipline, R1 lineage).

## Worker operating rules (all tasks)

1. Must-reads before touching anything: `bawan/followup-ksection-porting-contract.md` (full), this
   file, the reference files being ported (`TWSEMCPServer/tools/trading/market.py`,
   `.../company/basic_info.py`), and the landing files (`bawan/market_data/trading/market.py`,
   `.../company/basic_info.py`).
2. FORBIDDEN: `compress`, `decompress`, `search_context` (session-killers). Read files directly.
3. Fidelity: entries + formatters are **byte-verbatim** copies; the only allowed difference is the
   §2 header comment. Run the §0 fidelity `diff <(sed -n ...) <(sed -n ...)` self-check per entry
   and paste outputs in the report.
4. Gates per task (contract §6): scoped pytest, `lint-imports` 0 broken, scoped ruff (fix
   introduced, tolerate inherited), full `uv run pytest -q` 0 failed from C4 onward.
5. Commit inline after each green chunk — the 30m no-output watchdog SIGTERMs idle workers; a task
   that dies with work on disk is resumable, a task that dies uncommitted is not.
6. STOP and report (do not improvise) when: reference and contract disagree, a cited range doesn't
   match the file, a spec-node id collides, a gate fails outside the task's scope, or KF-R3 body is
   ambiguous.
7. Report format: files created/modified, commit hash, gate output tails, fidelity diffs, deviations
   (with contract §), open questions.