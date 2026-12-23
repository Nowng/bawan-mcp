# P2c Implementation Map — chips (籌碼面) domain

Date: 2026-12-13 · Status: plan of record for Task A/B/C dispatch
Predecessors: `../../../docs/design/2026-12-13-bawan-p2b-derivatives-plan.md` (shape template), `bawan/p2b-impl-map.md`, `bawan/p2b-porting-contract.md`
Inputs: `/tmp/p2c-inventory.md` (310 lines, researcher-verified), `bawan/node-inventory.md:57-86`,
design `../../../docs/design/2026-12-12-bawan-implementation-design.md` §5.4/§6/§7, store `.wagui/stores/bawan` (223 nodes).

## Scope

Port the **chips** domain: 26 confirmed spec nodes (`bawan.chips.*`), reference root
`TWSEMCPServer/` ≈ 2569 scoped lines = 16 source modules + 9 tool modules + `utils/institutional.py`.
Baseline gate: `cd bawan-mcp && uv run pytest tests/unit tests/contract` → **896 passed** (P2b close).

Node inventory (26, all `confirmed`):

| Group | Nodes | Disposition |
|---|---|---|
| TWSE sources (8) | `bfi82u`, `bfiauu`, `mi-margn`, `mi-qfiis`, `t86`, `twt93u`, `twtasu`, `twtb4u` | **port** (Task A1) |
| TDCC sources (2) | `tdcc-opendata`, `tdcc-qry-stock` (+ required dep `sources/tdcc/levels.py`) | **port** (Task A2) |
| Ranking helper (1) | `institutional-utils` (`utils/institutional.py`:24-33 `rank` + Literals/`yi`/`week_start`) | **port** (Task A2 → `bawan/chips/ranking.py`) |
| Already-ported sources (6) | `institutional-client`, `tpex-insti-daily`, `tpex-insti-summary`, `tpex-margin-balance`, `tpex-qfii`, `mops-insiders` | **verify-only** (Task C re-diff; inventory §2 proved byte-identical except imports) |
| Tools (9) | `block-trades-detail`, `foreign-holdings-history`, `institutional`, `institutional-amounts`, `margin-balance`, `short-sale-lending`, `mops-insiders-tools`, `otc-institutional-summary`, `shareholding-distribution` | **port** (B1: first 6 / 8 tools, B2: last 3 / 4 tools) |

12 MCP tool functions total: `get_block_trades_detail`, `get_foreign_holdings`,
`get_twse_institutional_investors_summary`, `get_twse_institutional_investors_by_stock`,
`get_market_institutional_amounts_history`, `get_margin_balance`,
`get_short_sale_lending_balance_history`, `get_short_sale_lending_trades_history`,
`get_company_board_shareholdings`, `get_company_insider_holding_changes`,
`get_otc_institutional_summary`, `get_shareholding_distribution`.

## Rulings (orchestrator, this plan — recorded in ledger at commit)

- **R1 flat layout**: `bawan/chips/` holds all 9 tool modules + `ranking.py` (no subdirs). Registry
  discovers top-level packages only; tags are per-package, subdirs would add no value. Basenames are
  unique across the 9 (reference `tools/history/institutional.py` → `bawan/chips/institutional.py`;
  the helper would collide, hence R2).
- **R2 helper name**: reference `utils/institutional.py` → `bawan/chips/ranking.py` (documented in the
  module docstring). Inventory §3: NOT `sources/` (zero HTTP), NOT `platform/` (chips vocabulary);
  consumers: 3 tool files. `rank`/`yi`/`week_start` + `SORT_LABELS`/`SIDES`/`PERIODS`/`Investor`/`Side`/`Period`
  Literals ported verbatim. Literal-sync discipline (ref comment `utils/institutional.py:17-18`):
  extend the literal-params test coverage — target currently has `tests/unit/test_params.py` only.
- **R3 SUMMARY_ROW_LABELS**: new `bawan/sources/constants.py` with just `SUMMARY_ROW_LABELS = ("總計", "合計")`
  and the reference comment (`TWSEMCPServer/utils/constants.py` tail). The file's `MSG_*` constants already
  exist in target `platform/` equivalents — do NOT port them. Consumers: `bfiauu`, `twt93u`, `twtasu`.
- **R4 `sources/tdcc/levels.py` included** (21 lines, not in original scope list — hard dependency of
  `opendata.py`, `qry_stock.py`, and the `shareholding_distribution` tool; `LevelHolding`, `TOTAL`).
  Scope addition noted in ledger; no spec conflict (nodes cite the consumers, digests verified).
- **R5 SOURCE_TAGS extension**: `bawan/platform/registry.py:57` `"bawan.chips": {tdcc, twse}` →
  `{tdcc, twse, tpex, mops}` (Task C). B2's tools read TPEx/MOPS data; tags drive `show_only_sources`
  hiding, so keeping them honest prevents serving broken tools under a source-off deployment.
  One-line platform change + ledger note + any registry-test update. Informational only — not a spec conflict.
- **R6 verify-only nodes**: the 6 already-ported source modules stay untouched; Task C re-runs the
  contract-recipe non-import diff and records results in the ledger (A3/D2 lesson: orchestrator verifies
  independently, never trusts worker self-reports).
- **R7 registration pattern**: P2b precedent `bawan/derivatives/taifex/put_call_ratio.py:23-28` —
  tool modules keep `def register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None)` +
  `_client = client or TWSEAPIClient.get_instance()` + nested `@mcp.tool` / `@handle_api_errors()`
  (the registry passes a `ToolRegistrar` that quacks like `mcp`). `bawan/chips/__init__.py` wires the
  9 modules explicitly, same shape as `derivatives/__init__.py` + `taifex/__init__.py`.
- **R8 dangling docstring self-resolves**: `bawan/market_data/otc/history.py:56` already says
  「上市股票請改用 get_margin_balance」— the reference becomes valid when B1 lands. No action.
- **R9 T86 has no special client**: inventory §4 — standard `TWSEAPIClient.fetch_json`. (Answers the
  B4-institutional client question; nothing bespoke to port.)

## Task decomposition

Pipeline: **A1 ∥ A2** (disjoint files) → **B1 ∥ B2** (disjoint files) → **C** (orchestrator).
Workers do NOT commit; orchestrator verifies + commits each task atomically (P2b discipline).

### Task A1 — TWSE source gateways (worker)
- Port 8 modules `TWSEMCPServer/sources/twse/{bfi82u,bfiauu,mi_margn,mi_qfiis,t86,twt93u,twtasu,twtb4u}.py`
  (832 ref lines) → `bawan/sources/twse/` (dir exists; currently price modules only) +
  `bawan/sources/constants.py` (R3).
- Nodes: `bawan.chips.{bfi82u,bfiauu,mi-margn,mi-qfiis,t86,twt93u,twtasu,twtb4u}`.
- Tests first (RED), then port (GREEN): `tests/unit/test_chip_twse_<name>.py` × 8. Canned JSON payloads
  in the TWSE `{"stat": "OK", "fields", "data"|"tables"}` envelope via `tests/helpers.py` scripted_server.
- Era quirks that MUST survive: t86 three layouts (12/16/19 fields, dealer+foreign split merge logic);
  mi_qfiis pre-2009-04-30 外資 naming; twt93u 2012-03-19 借券 group change (`old_layout`);
  bfiauu 交割期別 ≤2011-12-16 + 總計 skip; twtb4u `"".join(str(f).split())` field normalization (NOT .strip())
  + published-flag table detection; mi_margn two-table groups + detail-missing error path.
- Gate: `uv run pytest tests/unit -k chip_twse -q` green → full gate (896 baseline + new, expect all green;
  A1 touches nothing in the registry/server path).

### Task A2 — TDCC sources + chips package skeleton (worker)
- Port `TWSEMCPServer/sources/tdcc/{levels,opendata,qry_stock}.py` (210 ref lines) →
  `bawan/sources/tdcc/` (new dir, needs `__init__.py`).
- Node: `bawan.chips.{tdcc-opendata,tdcc-qry-stock}`.
- `bawan/chips/ranking.py` (R2) ← `TWSEMCPServer/utils/institutional.py` (42 lines). Node:
  `bawan.chips.institutional-utils`.
- `bawan/chips/__init__.py` skeleton (R7): explicit import + `register_tools` calls for ALL 9 tool
  modules. **Expected-red window**: the 9 modules don't exist until B lands → server-building tests
  fail (P2b A2 precedent: ledger records the exact expected-red count; C must close it). NOTHING else
  may fail.
- TDCC quirks: `opendata` = ~2.3 MB UTF-8-BOM CSV via `fetch_bytes(timeout=60, cache_ttl=3600)`,
  decode `"utf-8-sig"`, filter by code; `qry_stock` = stateful HTML form (GET page → one-time
  SYNCHRONIZER_TOKEN, harvest next from reply else reload; week `<select>` newest-first; POST fields
  incl. `SYNCHRONIZER_URI`/`sqlMethod=StockNo`; skip 差異數調整 + 查無此資料 single-cell rows; 合… → TOTAL;
  own `requests.Session` passed as `client.fetch_bytes(..., session=...)`; browser UA).
- Tests: `tests/unit/test_chip_tdcc_opendata.py`, `test_chip_tdcc_qry_stock.py` (HTML fixtures + stub
  session), `test_chip_ranking.py` (rank sides incl. zero-exclusion, yi, week_start, Literal↔mapping sync).
- Gate: unit tests green; full gate = 896 baseline + new + **recorded expected-red** (skeleton import).

### Task B1 — listed-market history tools (worker, after A1+A2)
- Port 6 modules `TWSEMCPServer/tools/history/{block_trades_detail,foreign_holdings_history,institutional,
  institutional_amounts,margin_balance,short_sale_lending}.py` (606 ref lines, 8 tools) →
  `bawan/chips/<same-name>.py`.
- Nodes: `bawan.chips.{block-trades-detail,foreign-holdings-history,institutional,institutional-amounts,
  margin-balance,short-sale-lending}`.
- Tool-specific fidelity: `CATEGORIES` map + industry-code regex `[0-9a-z]{2,7}`→upper else ToolError
  (institutional.py:29-34); "stock" drops 00-prefix codes locally (:77-78); ranking via
  `f.net(sort_by)` + `rank(...)`; split-group rendering pairs (外資/外資自營商, 自行/避險) only when both
  present (:136-148); amounts week-mode anchor walk ≤5 days from `week_start` + month always sends
  monthDate (institutional_amounts.py:53-61); margin `MAX_RETRY_DAYS=7` walk-back + for/else error +
  totals block only without filter + header from `DETAIL_FIELDS` last path segment; short-sale-lending
  old-vs-new 借券 layout via `b.old_layout`; block-trades local-only stock filter (endpoint has none).
- Tests: `tests/contract/test_chip_history_*.py` — stub client, tool names + schemas, rendered output,
  ToolError messages, pagination (Limit/Offset), local filters.

### Task B2 — OTC / MOPS / TDCC tools (worker, after A1+A2)
- Port 3 modules `TWSEMCPServer/tools/{mops/insiders,otc/institutional_summary,tdcc/shareholding_distribution}.py`
  (352 ref lines, 4 tools) → `bawan/chips/{insiders,otc_institutional_summary,shareholding_distribution}.py`.
- Nodes: `bawan.chips.{mops-insiders-tools,otc-institutional-summary,shareholding-distribution}`.
- Tool-specific fidelity: `TOTAL_LABELS` 7 stapap1 keys + `MAX_OUTPUT_ROWS=200` + `period()` both-or-neither
  ToolError + month 1–12 + `to_roc_year` (target: `..sources.mops.client:47`) + `use_code_param=True`;
  `InsiderChange.changed` filter + empty-hint message; OTC summary `TPEX_PERIODS`/`SCOPES`/`Scope` +
  no pagination + `yi()` rendering; TDCC `MAX_WEEKS=13` + `week_cache` dict + `threading.Lock` + FIFO
  eviction at `MAX_CACHED_WEEKS=2048` (tools run in worker threads — port as-is) + `time_budget(TREND_BUDGET=90)`
  decorator + `LEVELS` 1–17 labels + 大戶/散戶 level tuples + `Field(ge=1, le=MAX_WEEKS)` + weeks==1 →
  latest-week table else trend.
- Tests: `tests/contract/test_chip_{insiders,otc_institutional_summary,shareholding_distribution}.py`.

### Task C — integration (orchestrator, after B1+B2)
1. R5: extend `SOURCE_TAGS["bawan.chips"]` → `{tdcc, twse, tpex, mops}` (+ registry test if it asserts).
2. Live wiring probe: `build_server()` → **12/12 chips tools registered** (names listed above), total
   tool count = 896-era baseline + 12; probe script per P2b Task C.
3. Fidelity sweep (contract-recipe, orchestrator-run, independent):
   `diff <(grep -vE '^(import|from) ' ref) <(grep -vE '^(import|from) ' port)` per module —
   11 new source modules + 9 tool modules must be EMPTY except documented adaptations (ranking rename,
   R7 registrar chain); 6 verify-only modules re-diffed and recorded (R6).
4. Full gate green (expected-red closed), then ONE atomic commit per task boundary already made by A/B —
   C's own commit: registry line + any test updates + ledger/plan artifacts.
5. Ledger rows (`../../../docs/design/2026-12-12-bawan-p2-ledger.md`): one per task (commit, test counts, deviations,
   rulings R1–R9), closing entry with fidelity results + gate.

## Gate discipline

- Command: `cd /mnt/md0/raid0_home/sensei/works/stock/bawan-mcp && uv run pytest tests/unit tests/contract`
- Baseline 896 passed. Every task commit records exact numbers in the ledger. Expected-red windows only
  for the A2 skeleton (recorded count); C closes them. Green-or-blocked: no task closes with unexplained red.
- Spec conflicts (reference vs confirmed node behavior) → STOP, report to orchestrator, node goes
  `under_review` — never work around (wg-implement rule).

## Worker process rules (all tasks)

- **Never call `compress`/`decompress`/`search_context`** (P2c researcher lesson: self-folding wrecked
  context and burned the run).
- Write deliverables INCREMENTALLY: create the file after the first read batch, append/extend per module —
  never accumulate everything in context then write once.
- Read each reference file IN FULL before writing its port; port immediately after reading it.
- Reference wins on any test/reference conflict; fix the test, never weaken it. Verify display/date
  formats with byte/codepoint scans, never by eye (P2b slash-date lesson).
- Do not commit; do not touch files outside your disjoint list; do not edit the registry or `__init__`
  wiring beyond your task's scope.
- Report: files written, RED→GREEN test counts, targeted + full gate numbers, self-diff results,
  every deviation with reason, spec-conflict flags.