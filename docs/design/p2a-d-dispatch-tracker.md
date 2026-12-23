# P2a Phase-D dispatch tracker (9 workers, dispatched 2026-12-13 ~00:17)

**Rule (UPDATED — per-group integration):** integrate each group as its worker reports (review report → orchestrator re-verifies fidelity diffs independently → commit + wire → ledger row). Gate stays green at every commit (verified at HEAD 459fe6f = 583 via clean worktree; post-D2 = 623). Do NOT touch in-flight workers' files when staging.

| group | task | runId | status |
|---|---|---|---|
| history | D3+D3b | `del_mxkvkst1_nbhq` (resumed from lrg6) | ✅ complete (SIGTERM at 240m after work done) → committed 3d5da24 |
| market | D4 | `del_mxkmbzsa_jm85` | ✅ complete → committed 5793433 |
| otc | D5 | `del_mxkvkst2_qqoy` (resumed from mifh) | ✅ complete (SIGTERM no-output; margin port finished inline) → committed 3963768 + Ruling (D5-otc-margin) |
| mops | D6 | `del_mxkmbzsb_wzgc` (cancelled) | ✅ complete INLINE → ee5de7c + 44ce815 |
| macro | D8 | `del_mxkvkst2_fxeb` (resumed from giq1) | ✅ complete → committed 0669938 + wiring 459fe6f |
| etf | D7 | `del_mxkmbzsb_4uqo` | ✅ complete (report written post-SIGTERM) → committed 581cd25 |
| trading | D9 | `del_mxkmbzsb_zkst` | ✅ complete → committed 5793433 |
| realtime | D10 | `del_mxkmbzsb_zr4i` | ✅ complete → committed aea5550 |
| company-custom | D2 | `del_mxkvkst2_qr13` (resumed from x889) | ✅ complete → committed c2e6243 + Ruling (D2-register-count) |

Original runIds died: lrg6/mifh/giq1/x889 killed during grounding (zero artifacts); wzgc cancelled (D6 finished inline); jm85/zkst/4uqo/zr4i completed. Wiring: company D1 (5003c2f) → D2 extends company (c2e6243, no extra wiring); market/trading (5793433); mops (ee5de7c+44ce815); etf (581cd25); macro (0669938+wiring 459fe6f); realtime (aea5550); history (3d5da24); otc (3963768). Gate: 367 post-D1 → 428 → 567 → 583 (HEAD 459fe6f worktree) → 623 post-D2 → 704 post-D3 → **707 post-D5**. Ledger rows D1–D10 + rulings A1-ruff/B2-ruff/B4-institutional/C1-register/D1-factory/D4-consolidation/D2-register-count/D5-otc-margin appended. **ALL 9 GROUPS INTEGRATED — Phase D complete. P2a CLOSED 2026-12-13:** all 5 close-out gates pass — suite 707 passed @ 3963768, 66/66 nodes traced (port+test), 0 under_review nodes, tree clean, no cross-domain leakage. Fidelity trace + verdicts: `../../../docs/design/2026-12-12-bawan-p2a-verification-report.md`. Deferred→P2c: exright twtb4u, otc institutional/flows. Next: P2b derivatives.

Activity logs: `/tmp/acp-delegate/<runId>.activity`. Results: notification carries the result-file path.

## Integration plan (once all 9 report)
1. Review each worker report (result file). Note test counts, fidelity diffs, deviations/deferrals, any blockers.
2. `cd bawan-mcp && git status` — confirm new group dirs (`bawan/market_data/{history,market,otc,mops,etf,macro,trading,realtime}/`) + `tests/contract/test_*.py` + D2's new `company/{basic_info,esg,financials,news}.py` + extended `company/__init__.py`.
3. Wire `bawan/market_data/__init__.py` `register_tools`: add `from . import <group>; <group>.register_tools(registrar, client)` for history, market, otc, mops, etf, macro, trading, realtime (company already wired from D1). Keep C1 services intact.
4. Full gate: `uv run pytest tests/unit tests/contract -q`. Baseline was 367 (post-D1). Expect 367 + new group tests. If fail → diagnose per-group, fix or finish inline.
5. Verify no deferred tools were ported (history/institutional*, otc/institutional_summary, exright twtb4u, company SIMPLE bundles).
6. Commit per group (clean history, matches ledger rows). Base = current HEAD (5003c2f + D2's company edits if not committed).
7. Append ledger rows D2–D10 to `../../../docs/design/2026-12-12-bawan-p2-ledger.md` (format: `Task <N> (P2a): complete (commits <base>..<head>, tests: ... → N passed). <details>.`).
8. P2a gate: all `bawan.marketdata.*` spec nodes covered (fidelity trace) + no unresolved conflicts. Run `wagui_wg_coverage` / `wagui_wg_verify_citations` on the store if useful.
9. Report P2a completion to user (or blocked-stop if unresolved).

## Baseline facts
- Repo root `/mnt/md0/raid0_home/sensei/works/stock`; bawan-mcp/ is own git; HEAD after D1 = 5003c2f.
- Gate after D1 = 367 passed (tests/unit + tests/contract).
- market_data/__init__.py currently delegates ONLY to company (D1). C1 services (market_snapshot, price_series) live under market_data/services/.
- Import mapping + fidelity rule: see `bawan/p2a-d-porting-contract.md`.