---
id: bawan.technical.service.impl-2
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Run the Bollinger analysis implementation
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 264
    endLine: 272
    digest: sha256:e58432b7e3abc1ad23d658edfd9f0a99dbfada4097b2262829dca8d9c22cfb7d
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

Fetches the prepared Bollinger frame, guards Close and the band columns on the most recent bar, and returns analyze_bollinger's result.