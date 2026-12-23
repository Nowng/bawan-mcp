# P2b implementation plan — TAIFEX derivatives port (17 nodes)

> **For agentic workers:** this plan is executed task-by-task. Foundation tasks (A1/A2) run inline (orchestrator); tool tasks (B1/B2) run as parallel workers under `bawan/p2b-porting-contract.md`; integration (C) runs inline. Read the task's contract + impl-map rows before touching code.
>
> **Plan:** `../../../docs/design/2026-12-13-bawan-p2b-derivatives-plan.md` · **Design:** `../../../docs/design/2026-12-13-bawan-p2b-derivatives-design.md`
> **Spec authority:** wagui store — 17 nodes `bawan.derivatives.*` (list + src paths/ranges: `bawan/p2-node-map.md:205-256`)
> **Implementation map:** `bawan/p2b-impl-map.md` (exact reference signatures, line ranges, imports, target-side facts)
> **Oracle / ground truth:** reference tree `../TWSEMCPServer/` @ 3e5788a (read-only; never edit)
> **Builds on:** bawan-mcp HEAD `3963768` — P2a complete (market_data 7 groups + otc/history/company-custom; platform infra; gate **704 passed**)

## Goal

Port the 17 confirmed `bawan.derivatives.*` spec nodes (TAIFEX domain) from `TWSEMCPServer/` into `bawan-mcp` as a faithful port: `bawan/sources/taifex/` (client helpers + 6 source modules) and `bawan/derivatives/taifex/` (10 tool modules), with unit + contract tests, registry auto-discovery wiring, and a green full gate at every commit.

## Architecture

Three layers, dependency-ordered (no cycles):

1. **Platform (exists, no changes needed):** `TWSEAPIClient.fetch_json` / `fetch_bytes` (both support headers/method/cache_ttl; api_client docstrings already name taifex.com.tw), `ToolRegistrar.tool`, `handle_api_errors`, `UpstreamFormatError`, `time_budget`/`deadline`, formatters.
2. **Sources (foundation — orchestrator inline):** `bawan/sources/taifex/` — `helpers.py` (faithful port of ref `utils/taifex.py`: constants + `parse_yyyymmdd`/`parse_date_range`/`decode_and_parse_csv`/`fetch_period`/`download_form`/`is_contract_code`/`is_stock_code`/`stock_futures_contracts`), `download.py` (`download_table`, `trade_date`, `number`, `count`), then the 5 download gateways `daily_report.py`, `institutional.py`, `large_traders.py`, `put_call_ratio.py`, `ticks.py` (ticks uses `client.fetch_bytes` directly for zips, `timeout=120`, NOT download.py).
3. **Tools (workers, parallel):** `bawan/derivatives/taifex/` — 10 tool modules, each keeping `def register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None)` verbatim + `@mcp.tool` + `@handle_api_errors()`. Cluster A: `daily_market_report`, `futures_position`, `institutional_details`, `institutional_general`, `large_traders_oi`. Cluster B: `intraday`, `put_call_ratio`, `margin`, `options_analytics`, `trading_statistics`. Clusters touch disjoint files; both depend only on layers 1–2.

Registry needs **no edit**: `bawan/platform/registry.py:56` already carries `"bawan.derivatives": frozenset({"taifex"})` in SOURCE_TAGS and `discover_tool_modules()` auto-discovers any `bawan/<domain>/` not in `_INFRASTRUCTURE_PACKAGES` (:177-178). `bawan/sources/` is infrastructure → `sources/taifex/` is never discovered as a tool package.

## Scope decisions

- **UN-deferred for P2b:** ref `utils/taifex.py` → `bawan/sources/taifex/helpers.py` (in scope; P2a had deferred it).
- **Still deferred to P2c:** ref `utils/institutional.py` (B4-institutional ruling) — no P2b node cites it; `otc` margin-adjacent institutional tooling stays out.
- **Prompts EXCLUDED** → P3 (design decision, recorded).
- **No builder-check round** (call made; recorded in design doc) — fidelity is enforced instead by per-task import-only-diff + orchestrator re-verification at integration.
- Reference `tools/taifex/__init__.py` is a docstring-only file (no register_tools) — bawan side ADDS the delegation `__init__.py`s (P2a group pattern), which is a wiring addition, not a port.

## Global constraints

1. **Fidelity-first:** tool/source bodies are ported verbatim; ONLY import lines change (mapping table in contract). Fidelity check per module: `diff <(grep -v '^from ' ref) <(grep -v '^import ' ref | grep -v '^\s*$') <(grep -v '^from ' ported) ...` → empty (protocol verified in P2a).
2. **Never stub a missing symbol** — if a reference symbol has no bawan counterpart, STOP and report; do not invent.
3. **Gate green at every COMMIT** (`.venv/bin/python -m pytest` in bawan-mcp; baseline 704). Workers run only their own tests and never commit.
4. `block_network` autouse fixture (tests/conftest.py:16) stays armed; all HTTP in tests goes through `scripted_server` (tests/helpers.py:9) on 127.0.0.1.
5. Workers never touch: `bawan/derivatives/__init__.py`, `bawan/derivatives/taifex/__init__.py`, `tests/helpers.py`, other clusters' files, `bawan/market_data/**`, ledger, reference tree.
6. Reference tree is read-only ground truth.

## Review Focus (≤5 failure modes; each pinned to a task test)

| # | Failure mode | Pinned by |
|---|--------------|-----------|
| 1 | **Mangled upstream payloads:** HTML error pages served as HTTP 200 (cp950/Big5) must yield `None` from `decode_and_parse_csv`, never a crash or mojibake rows; corrupt ticks zips (`BadZipFile`/`IndexError`) must raise `UpstreamFormatError` per ref | A1 unit (HTML-as-200 fixture), A2 unit (bad-zip fixture) |
| 2 | **Deadline discipline:** `fetch_period` latest-day walk (≤`LATEST_LOOKBACK_DAYS=12`, budget `LATEST_LOOKUP_BUDGET=60`s) and intraday `INTRADAY_BUDGET=120` must return gracefully when upstream is slow — never hang past budget | A1 unit (budget-exhausted stub), B2 contract (intraday slow-stub) |
| 3 | **POST form + browser UA:** `download_table` must send `method="POST"`, `data=download_form(...)`, `headers=TAIFEX_HEADERS` — default requests UA gets HTML back from taifex.com.tw | A1 contract-style unit asserting recorded request via `scripted_server` do_POST |
| 4 | **Server-side span limits surface verbatim:** put_call_ratio max 30 days; options large-traders ≥1-year spans rejected server-side; tool-level `MAX_SPAN_DAYS` 31 (daily-report, large-traders) / 92 (institutional family) — reference error text, not swallowed | A2 unit, B1/B2 contract tests |
| 5 | **Degenerate openapi payloads:** `data: []` → "查無…" message path; `None`/non-list → graceful handling (margin, options-analytics, trading-statistics) | B2 contract tests |

## File structure

```
bawan-mcp/
├── bawan/
│   ├── sources/taifex/            # NEW (foundation, A1/A2 — orchestrator)
│   │   ├── __init__.py
│   │   ├── helpers.py             # ← ref utils/taifex.py (UN-deferred)
│   │   ├── download.py            # ← ref sources/taifex/download.py
│   │   ├── daily_report.py        # ← ref sources/taifex/daily_report.py
│   │   ├── institutional.py       # ← ref sources/taifex/institutional.py
│   │   ├── large_traders.py       # ← ref sources/taifex/large_traders.py
│   │   ├── put_call_ratio.py      # ← ref sources/taifex/put_call_ratio.py
│   │   └── ticks.py               # ← ref sources/taifex/ticks.py
│   └── derivatives/               # NEW (tools, B1/B2 workers + C wiring)
│       ├── __init__.py            # domain entry: register_tools(registrar, client=None) → .taifex (orchestrator, task C)
│       └── taifex/
│           ├── __init__.py        # group entry: delegates to 10 modules (orchestrator, task C)
│           ├── daily_market_report.py   # B1
│           ├── futures_position.py      # B1
│           ├── institutional_details.py # B1
│           ├── institutional_general.py # B1
│           ├── large_traders_oi.py      # B1
│           ├── intraday.py              # B2
│           ├── put_call_ratio.py        # B2
│           ├── margin.py                # B2
│           ├── options_analytics.py     # B2
│           └── trading_statistics.py    # B2
├── tests/
│   ├── helpers.py                 # MODIFIED: scripted_server gains do_POST (orchestrator, A1 ONLY)
│   ├── fixtures/taifex/           # NEW: canned CSV/zip/JSON samples (A1/A2; B workers add as needed under their test files' control)
│   ├── unit/test_taifex_helpers.py, test_taifex_download.py       # A1
│   ├── unit/test_taifex_daily_report.py, test_taifex_institutional.py,
│   │        test_taifex_large_traders.py, test_taifex_put_call_ratio.py,
│   │        test_taifex_ticks.py                                    # A2
│   └── contract/test_taifex_<module>.py                            # B1 (5 files), B2 (5 files)
```

## Execution order & dependencies

```
A1 (helpers + download + scripted_server do_POST)   [orchestrator, inline]
  └─> A2 (5 source gateways + fixtures)             [orchestrator, inline]
        └─> COMMIT foundation (A1+A2, gate green)
              └─> B1 ─┐   parallel workers, disjoint files
                  B2 ─┘
                    └─> orchestrator re-verify fidelity diffs per module → COMMIT tools+wiring
                          └─> C: full gate + registry discovery check + fidelity trace + ledger rows
```

- B1/B2 dispatch AFTER foundation commit (workers ground on real `bawan/sources/taifex/`).
- Orchestrator pre-creates the two `__init__.py` skeletons (lazy imports, P2a `market_data/__init__.py` template) **before dispatching workers** so module imports work, but they are committed only in the tools commit (after both clusters land) — gate stays green at every commit.
- Integration is per-phase (foundation commit, then tools commit), per the updated P2a tracker rule.

## Fidelity trace matrix (17 nodes)

| Spec node | Reference src | Task | Test file |
|---|---|---|---|
| `taifex-client` | `utils/taifex.py:47-167` | A1 | `tests/unit/test_taifex_helpers.py` |
| `taifex-download` | `sources/taifex/download.py:15-57` | A1 | `tests/unit/test_taifex_download.py` |
| `taifex-daily-report` | `sources/taifex/daily_report.py` | A2 | `tests/unit/test_taifex_daily_report.py` |
| `taifex-institutional` | `sources/taifex/institutional.py` | A2 | `tests/unit/test_taifex_institutional.py` |
| `taifex-large-traders` | `sources/taifex/large_traders.py` | A2 | `tests/unit/test_taifex_large_traders.py` |
| `taifex-put-call-ratio` | `sources/taifex/put_call_ratio.py` | A2 | `tests/unit/test_taifex_put_call_ratio.py` |
| `taifex-ticks` | `sources/taifex/ticks.py` | A2 | `tests/unit/test_taifex_ticks.py` |
| `bawan.derivatives.daily-market-report` | `tools/taifex/daily_market_report.py:45-161` | B1 | `tests/contract/test_taifex_daily_market_report.py` |
| `bawan.derivatives.futures-position` | `tools/taifex/futures_position.py:35-62` | B1 | `tests/contract/test_taifex_futures_position.py` |
| `bawan.derivatives.institutional-details` | `tools/taifex/institutional_details.py:88-150` | B1 | `tests/contract/test_taifex_institutional_details.py` |
| `bawan.derivatives.institutional-general` | `tools/taifex/institutional_general.py:27-58` | B1 | `tests/contract/test_taifex_institutional_general.py` |
| `bawan.derivatives.large-traders-oi` | `tools/taifex/large_traders_oi.py:46-119` | B1 | `tests/contract/test_taifex_large_traders_oi.py` |
| `bawan.derivatives.intraday` | `tools/taifex/intraday.py:36-198` | B2 | `tests/contract/test_taifex_intraday.py` |
| `bawan.derivatives.put-call-ratio` | `tools/taifex/put_call_ratio.py:27-60` | B2 | `tests/contract/test_taifex_put_call_ratio.py` |
| `bawan.derivatives.margin` | `tools/taifex/margin.py:18-96` | B2 | `tests/contract/test_taifex_margin.py` |
| `bawan.derivatives.options-analytics` | `tools/taifex/options_analytics.py:18-109` | B2 | `tests/contract/test_taifex_options_analytics.py` |
| `bawan.derivatives.trading-statistics` | `tools/taifex/trading_statistics.py:23-103` | B2 | `tests/contract/test_taifex_trading_statistics.py` |

## Gate

- Per commit: `.venv/bin/python -m pytest` (full suite) from `bawan-mcp/` — must be all-green (baseline 704; +A1/A2 unit tests; +B1/B2 contract tests; target ≈ 704 + ~50).
- Discovery check (task C): `discover_tool_modules()` finds `bawan.derivatives`; `register_tools` chain imports all 10 modules without error (run via a scratch registration script or `test_server_skeleton.py`-style smoke).
- Fidelity: per-module import-only diff empty (contract §Fidelity).
- Ledger: append P2b rows (task → node → commit) to `../../../docs/design/2026-12-12-bawan-p2-ledger.md`.

---

### Task A1 — TAIFEX helpers + download gateway + POST test harness  *(orchestrator inline)*

- **Spec:** `bawan.derivatives.taifex-client` (ref `utils/taifex.py:47-167`), `bawan.derivatives.taifex-download` (ref `sources/taifex/download.py:15-57`).
- **Files:** `bawan/sources/taifex/{__init__.py,helpers.py,download.py}`; `tests/unit/test_taifex_{helpers,download}.py`; `tests/fixtures/taifex/` (CSV + HTML-as-200 samples); `tests/helpers.py` (add `do_POST` to `scripted_server`, same response queue — orchestrator-only file).
- **Interface:** `helpers.py` = faithful port of ref `utils/taifex.py`, import lines remapped per contract table (constants `TAIFEX_HEADERS`, `TAIFEX_DOWNLOAD_BASE`, `TAIFEX_CACHE_TTL=300`, `LATEST_LOOKBACK_DAYS=12`, `LATEST_LOOKUP_BUDGET=60`, `SSF_LISTS_URL`, `SSF_LISTS_CACHE_TTL`; `ParsedCsv`; `parse_yyyymmdd`, `parse_date_range`, `decode_and_parse_csv`, `fetch_period`, `download_form`, `is_contract_code`, `is_stock_code`, `stock_futures_contracts`). `download.py` = `download_table(client, gateway, params=None, url=None) -> Optional[List[List[str]]]` + `trade_date`/`number`/`count` wrappers, verbatim bodies.
- **TDD:** RED — scripted_server do_POST records method/headers/form-body (Review Focus 3); HTML-as-200 → `None` (Focus 1); cp950 CSV → parsed rows; `fetch_period` deadline path with slow stub (Focus 2). GREEN — port modules. Then run both unit files.
- **Scope:** no tool modules; no `bawan/derivatives/`; no commit of skeletons yet.

### Task A2 — five download source gateways  *(orchestrator inline)*

- **Spec:** `taifex-daily-report`, `taifex-institutional`, `taifex-large-traders`, `taifex-put-call-ratio`, `taifex-ticks`.
- **Files:** `bawan/sources/taifex/{daily_report,institutional,large_traders,put_call_ratio,ticks}.py`; `tests/unit/test_taifex_<module>.py`; canned fixtures (CSV bytes per gateway; ticks zip fixture + corrupt-zip fixture).
- **Interface:** faithful ports per impl-map signatures — e.g. `futures_quotes`/`option_quotes`/`has_regular_session` + quote dataclasses; `institutional_totals` (unit=百萬元) / `institutional_split` (unit=千元, prefixes 期貨/選擇權) + position dataclasses; `futures_large_traders`/`option_large_traders`; `put_call_ratios`; ticks `trading_days`/`trades`/`products` via `client.fetch_bytes` zip path (`timeout=120`, `BadZipFile`/`IndexError` → `UpstreamFormatError`, Focus 1).
- **TDD:** RED per gateway against canned fixtures (incl. span-limit rejection paths, Focus 4); GREEN ports. Run all five unit files.
- **Scope:** no tools; no wiring. **COMMIT point:** foundation commit (A1+A2) after full gate green.

### Task B1 — Cluster A tool modules  *(worker, parallel with B2)*

- **Spec:** `daily-market-report`, `futures-position`, `institutional-details`, `institutional-general`, `large-traders-oi` (5 nodes).
- **Files:** ONLY `bawan/derivatives/taifex/{daily_market_report,futures_position,institutional_details,institutional_general,large_traders_oi}.py` + `tests/contract/test_taifex_<module>.py` (5).
- **Interface:** per module `def register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None)` VERBATIM (+ `from fastmcp import FastMCP`, `_client = client or TWSEAPIClient.get_instance()`, `@mcp.tool`, `@handle_api_errors()`); tool functions keep reference names/params/defaults (`get_daily_futures_market_report(contract="TX", start_date="", end_date="")`, `get_futures_institutional`, `get_institutional_traders_by_futures/by_options/calls_puts`, `get_institutional_general`, `get_large_traders_futures_oi`/`get_large_traders_options_oi`). Constants (`MAX_SPAN_DAYS` 31/92, `MAX_OUTPUT_ROWS=300`, `_TYPE_LABELS`, `_SETTLE_LABELS`) and helper functions (`_summary`, `format_trader_rows`, `_query`, `_render`, `month_label`, `_positions`) ported verbatim.
- **TDD:** contract tests per module — registration via `ToolRegistrar`/`FastMCP` test double; span-limit errors verbatim (Focus 4); row caps; stubbed source gateways (monkeypatch `bawan.sources.taifex.*` functions) returning canned rows.
- **Scope:** only own 5 modules + own tests; never touch `__init__.py` skeletons, sources, other cluster, `tests/helpers.py`; no commit; run only own contract tests.

### Task B2 — Cluster B tool modules  *(worker, parallel with B1)*

- **Spec:** `intraday`, `put-call-ratio`, `margin`, `options-analytics`, `trading-statistics` (5 nodes).
- **Files:** ONLY `bawan/derivatives/taifex/{intraday,put_call_ratio,margin,options_analytics,trading_statistics}.py` + `tests/contract/test_taifex_<module>.py` (5).
- **Interface:** same verbatim `register_tools` pattern; tools `get_futures_intraday(contract="TX", date="", interval=5, session="day", ...)`, `get_put_call_ratio(start_date="", end_date="")`, `get_index_futures_margin(contract="")`, `get_stock_futures_margin(stock_code="")`, `get_options_delta(...)`, `get_options_oi_change()`, `get_annual_trading_volume(contract="")`, `get_monthly_trading_statistics(market="futures")`. Types `Interval = Literal[1,5,15,30,60]`, `Session = Literal["day","night","all"]`, `Market = Literal["futures","options"]`, `SESSIONS`, `MAX_BARS=300`, `MAX_PARSED=16`, `INTRADAY_BUDGET=120` ported verbatim; openapi URLs (`/v1/IndexFuturesAndOptionsMargining`, `/v1/SingleStockFuturesMargining`, `/v1/DailyOptionsDelta`, `/v1/va01`, `/v1/AnnualTradingVolume`, monthly-stats map) exact; JSON tools call `client.fetch_json(url, headers=TAIFEX_HEADERS)`.
- **TDD:** contract tests — registration; openapi empty/`None`/non-list payloads (Focus 5); intraday bar-building + budget path (Focus 2); put-call-ratio 30-day span (Focus 4); `session_of` boundaries.
- **Scope:** identical HARD scope rules as B1.

### Task C — wiring, verification, close-out  *(orchestrator inline)*

- **Files:** `bawan/derivatives/__init__.py` + `bawan/derivatives/taifex/__init__.py` (skeletons pre-created before dispatch; committed here); `../../../docs/design/2026-12-12-bawan-p2-ledger.md` (P2b rows); tracker close.
- **Steps:** (1) re-verify fidelity import-only diff for all 10 tool modules + 7 source modules vs reference; (2) run B1+B2 contract tests; (3) full gate; (4) discovery check — `discover_tool_modules()` finds `bawan.derivatives`, `register_tools` chain imports all 10; (5) commit tools + wiring (gate re-run on clean worktree); (6) append ledger rows task→node→commit; (7) 17-node fidelity trace check (`wagui` citation pass) + verification report `../../../docs/design/2026-12-13-bawan-p2b-verification-report.md`.
- **Scope:** no new behavior; fixes only via reported deviations.

---

## Self-review checklist (plan author)

- [x] Spec coverage: all 17 nodes appear in the trace matrix with a task and a test file.
- [x] Step scan: every task has Files / Interface / TDD / Scope; A1→A2→(commit)→B1∥B2→C ordering has no forward dependencies.
- [x] Type consistency: signatures in tasks match impl-map reference signatures; `register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None)` identical to P2a pattern.
- [x] Review Focus: 5 failure modes, each pinned to a named task test; none require new platform APIs (fetch_bytes/fetch_json verified sufficient).
- [x] Proportionality: foundation inline (small, shared), tools parallelized by cluster (disjoint files), integration single-writer — matches P2a-proven shape.