---
id: bawan.market-data.history.symbols.register-tools
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register symbols tool
sources:
  - path: bawan-mcp/bawan/market_data/history/symbols.py
    startLine: 91
    endLine: 95
    digest: sha256:c951e575b0f9f2cdba85e8bcbd63fc2dbccc6dfae902c847e8d7db88f00f84aa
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

Registers list_symbols with the registrar under the name market_data_list_symbols with a read-only annotation.