---
id: bawan.research.provider-anue
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Anue (cnyes) news search provider (authored, additive)
sources:
  - path: bawan-mcp/bawan/p4e-porting-contract.md
    startLine: 219
    endLine: 291
    digest: sha256:0f70f718d5418d930aa4deeea7da1020d2d756465404cc4f591ce4d993b964ca
    certainty: static
edges: []
review:
  - at: 2026-12-15
    by: orchestrator
    action: create
    note: "P4e authored provider spec (R5): Anue/cnyes news search provider, task D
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
    note: P4e authored spec verified against contract §7.2; confirming per user
      authorization (m09932)
  - at: 2026-12-15
    by: orchestrator
    action: transition
    note: authored spec verified (citations pass); user pre-authorized P4e trio
      (m09932); design v2 ruling R5
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "P4e-D landed 2026-12-15 (commit 0413f88):
      bawan/research/providers/anue.py authored per contract §7.2 — cnyes public
      JSON search (https://api.cnyes.com/media/api/v1/search/news?q=&page=,
      20/page; /newslist/category/{slug}?page=&limit= honors limit), items under
      items.data[], article URL https://news.cnyes.com/news/id/{newsId},
      w-dwdata-hub precedent (pageLimit 30, pageDelayMs 500, retryStatus [403]).
      Offline tests (tests/research/test_anue.py). Citations re-verified ✓
      (passRate 1.0) at P4e-F close."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Citation line range shifted 211-283→219-291: §7.2 content byte-identical
      (digest unchanged 0f70f718…) but ddcff0d (FinMind v4 drift alignment,
      2026-12-16) inserted lines above, moving the section. Spec requirement
      unchanged."
---

