---
id: bawan.market-data.history.symbols.require-engine
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Require configured engine
sources:
  - path: bawan-mcp/bawan/market_data/history/symbols.py
    startLine: 47
    endLine: 52
    digest: sha256:fc268657562c4f7d98686c06833847ea5a707a351c6fb4afcabe99017441a8eb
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

Returns the module-level engine instance, raising RuntimeError when configure(engine) has not been called.