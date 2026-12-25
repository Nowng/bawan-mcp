---
id: bawan.technical.service.prepared-frame
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch and prepare the analysis frame
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 194
    endLine: 204
    digest: sha256:34c3b29bd1c759e6b6e6f75e37b817243bf77217108ae20b1eac9820b22ef11b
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

WHEN a ticker's analysis frame is needed, THE TECHNICAL SERVICE SHALL fetch history over a calendar window padded to at least 400 days — the sma_long warmup floor — and merge all indicator columns onto it.