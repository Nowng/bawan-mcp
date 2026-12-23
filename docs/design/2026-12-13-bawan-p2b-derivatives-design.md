# P2b Derivatives Port — Design (approved 2026-12-13)

**Status:** approved by sensei ("按照你的方式進行", 2026-12-13). Record of the design settled in conversation.

## Intent & why

Port the 17 confirmed `bawan.derivatives.*` spec nodes (TAIFEX futures/options: daily market report, institutional positions, options analytics, margin, intraday, trading statistics) from `TWSEMCPServer/` into `stock/bawan-mcp` as the `bawan.derivatives` domain package — the second phase of the P2 roadmap (P2a marketdata closed 2026-12-13 @ `3963768`, 707 tests green).

## Scope

- **In:** 17 confirmed store nodes = 1 client (`TWSEMCPServer/utils/taifex.py`) + 6 source modules (`TWSEMCPServer/sources/taifex/`: download, daily_report, institutional, large_traders, put_call_ratio, ticks) + 10 tool modules (`TWSEMCPServer/tools/taifex/`: daily_market_report, futures_position, institutional_details, institutional_general, intraday, large_traders_oi, margin, options_analytics, put_call_ratio, trading_statistics). Registry wiring (remove skip-list entry), unit + contract tests, ledger rows, verification report.
- **Out:** `bawan.prompts.taifex-derivatives` (prompts domain → P3). No chips/technical tools. No new spec mining — all 17 nodes confirmed since 2026-12-12 review.

## Constraints

- Dependency chain **client → sources → tools**: the tool layer cannot be ported in parallel with the source layer (unlike P2a's flat groups).
- Fidelity-first: byte-level diffs against `TWSEMCPServer/` refs per module (P2a contract pattern); refs must be unchanged (digest re-verify before porting; drift → re-anchoring ruling).
- Reuse P1/P2a platform infra: `ToolRegistrar`, `handle_api_errors`, `bawan.sources` layout (columns, formatters, date helpers, caching), `SOURCE_TAGS` (`bawan.derivatives→{taifex}` already wired in P1).
- Gate green at every commit (full suite `tests/unit` + `tests/contract`).

## Approaches considered (execution shape)

1. **Foundation inline + 2 parallel tool workers (CHOSEN).** Orchestrator ports client + 6 source modules inline (small, interdependent, needs care), then 2 workers port the tool clusters in parallel (A: positions/margin/put-call-ratio/daily-report family; B: intraday/analytics/large-traders/stats), each under the P2a porting contract with fidelity diffs. Orchestrator re-verifies independently, wires, commits per group. Balances the dependency chain against worker-churn risk seen in P2a.
2. All-inline — simplest, slowest wall-clock; rejected because the two tool clusters are genuinely independent once sources land.
3. 4–5 parallel workers — more integration risk than the job warrants; P2a's dead-run/SIGTERM churn argues against heavy fan-out at this scale.

## The how I decided (orchestrator calls)

- Tool-cluster split by data dependency, not alphabetically: cluster A = tools whose sources are daily_report/institutional/large_traders/put_call_ratio; cluster B = intraday (ticks), options_analytics, trading_statistics, margin.
- `bawan/derivatives/` package layout mirrors `bawan/market_data/`: `__init__.py` with `register_tools(registrar, client)`, subpackages `sources/` (client + download + fetchers) and `tools/` per P2a precedent (final layout fixed in the plan).
- Worker dispatch reuses `bawan/p2a-d-porting-contract.md` verbatim where possible (fidelity diff protocol, TDD RED→GREEN, no-commit rule).

## Left to the plan

Task decomposition with node→module→test matrix, exact interfaces per module, dispatch tracker, close-out gates. No open builder questions: architecture is identical to P2a precedent, so no builder-check round was run (recorded as a call).
