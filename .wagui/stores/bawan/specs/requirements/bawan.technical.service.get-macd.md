---
id: bawan.technical.service.get-macd
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Analyze MACD for a ticker
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 222
    endLine: 246
    digest: sha256:6f7491a80abdb9c275f7678c2b8347ecd4147bb28c26e7b48e06b53cd4db8db1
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

WHEN MACD analysis is requested, THE TECHNICAL SERVICE SHALL compute it over the prepared frame with optional fast, slow, and signal period overrides, guard Close, macd, macd_signal, and macd_hist on the latest bar, and return the MACDAnalysis.