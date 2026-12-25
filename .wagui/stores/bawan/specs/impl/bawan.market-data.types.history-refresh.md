---
id: bawan.market-data.types.history-refresh
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Frozen price-history refresh descriptor type
sources:
  - path: bawan-mcp/bawan/market_data/types.py
    startLine: 29
    endLine: 33
    digest: sha256:dc4f9ce8c0f1c193d6848c519941fcd4602fc323e3a734616bf2fcd1b5691755
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
---

Frozen dataclass describing a price-history refresh job: generation number, start/end date range, and the already-cached dates.