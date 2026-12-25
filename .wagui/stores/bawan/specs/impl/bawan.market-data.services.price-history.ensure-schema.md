---
id: bawan.market-data.services.price-history.ensure-schema
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Ensure price schema lazily under a lock
sources:
  - path: bawan-mcp/bawan/market_data/services/price_history.py
    startLine: 92
    endLine: 99
    digest: sha256:5f0b9fc5238aff47730e4ba6eeab0cac47b77144f7295d2fe4aefad89ceb9980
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

Creates the market-data schema on first use under an async lock with a double-check, so construction never touches the database and registration-time wiring stays hermetic.