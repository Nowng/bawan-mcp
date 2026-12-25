---
id: bawan.market-data.price-history-store.get-or-create-stock
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Get or create a stock row for a symbol
sources:
  - path: bawan-mcp/bawan/market_data/price_history_store.py
    startLine: 88
    endLine: 113
    digest: sha256:693770a85c832c487fc24f8ca5ef5c040607b3b0a1a3624e583781e8bea9adeb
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

WHEN a stock row is needed for a symbol, THE PRICE HISTORY STORE SHALL return its id, inserting conflict-safely with a dialect upsert on SQLite/PostgreSQL or a savepoint guard elsewhere, and raise RuntimeError if the row still cannot be resolved.