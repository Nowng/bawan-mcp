---
id: bawan.market-data.history.symbols.iso
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Normalize date value to ISO string
sources:
  - path: bawan-mcp/bawan/market_data/history/symbols.py
    startLine: 55
    endLine: 59
    digest: sha256:6600664686153e90b9cd3a463d95895969f1c2be1c6c5998d2091cb3f06e6d46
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

Returns None unchanged, otherwise the value's isoformat() string, falling back to str() for values that lack isoformat.