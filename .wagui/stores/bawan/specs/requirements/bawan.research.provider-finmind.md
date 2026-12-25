---
id: bawan.research.provider-finmind
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: FinMind news search provider (authored, additive)
sources:
  - path: bawan-mcp/bawan/p4e-porting-contract.md
    startLine: 124
    endLine: 218
    digest: sha256:6f4a84d0b14fa0b055ed31c91ba446d97199e2957297b0c4ec05b345919a5970
    certainty: static
edges: []
review:
  - at: 2026-12-15
    by: orchestrator
    action: create
    note: "P4e authored provider spec (R4): FinMind TW-news search provider, task C
      landing"
  - at: 2026-12-15
    by: orchestrator
    action: edit
    note: fix source path to repo-root-relative (bawan-mcp/bawan/...)
  - at: 2026-12-15
    by: orchestrator
    action: edit
    note: "digest convention: sha256 of line range minus trailing newline (confirmed
      against bawan.backtest.analysis)"
  - at: 2026-12-15
    by: orchestrator
    action: transition
    note: P4e authored spec verified against contract §7.1; confirming per user
      authorization (m09932)
  - at: 2026-12-15
    by: orchestrator
    action: transition
    note: authored spec verified (citations pass); user pre-authorized P4e trio
      (m09932); design v2 ruling R4
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "P4e-C landed 2026-12-15 (commit ec5789c):
      bawan/research/providers/finmind.py authored per contract §7.1 — FinMind
      GET
      /api/v4/data?dataset=TaiwanStockNews&data_id={code}&start_date=YYYY-MM-DD
      (one day/request, 600 req/hr budget honored), Bearer token from
      FINMIND_API_TOKEN (嚴禁 hard-code), graceful skip when token absent. Offline
      tests + env-gated live test (tests/research/test_finmind.py). Citations
      re-verified ✓ (passRate 1.0) at P4e-F close."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Citation refreshed: §7.1 range 124-210→124-218, digest
      92f4355c…→6f4a84d0…. Content legitimately updated by ddcff0d (2026-12-16):
      FinMind drift detector aligned with live v4 schema (Option A) — GET
      /api/v4/data?dataset=TaiwanStockNews, one-day-per-request. Spec
      requirement (authored additive provider) unchanged; implementation landed
      ec5789c."
---

