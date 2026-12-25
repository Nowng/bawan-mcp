---
id: bawan.market-data.history.symbols.configure
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Configure module engine seam
sources:
  - path: bawan-mcp/bawan/market_data/history/symbols.py
    startLine: 36
    endLine: 44
    digest: sha256:83a037b6cc11e4136c1414273aa465258fa9a39450cfd64ce34966228cf7fdfd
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

Stores the given engine instance in the module-level seam that every symbols tool function calls through, keeping engine construction out of the tool functions.