---
id: bawan.technical.service.impl
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Run the MACD analysis implementation
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 241
    endLine: 244
    digest: sha256:1cac08837282ac688b9ebe74f7ab7c7b74bd2aed01428f02ff8e1cfa17392679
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

Fetches the prepared MACD frame, guards Close, macd, macd_signal, and macd_hist on the most recent bar, and returns analyze_macd's result.