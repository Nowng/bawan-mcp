---
id: bawan.market-data.price-history-store.lock-history-state
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Read history state under the stock row lock
sources:
  - path: bawan-mcp/bawan/market_data/price_history_store.py
    startLine: 192
    endLine: 207
    digest: sha256:365d5d79056436b84ce0a6b5ea5299e1562552d3e0fe44b529201ff73973165d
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

WHEN the stored coverage state is read, THE PRICE HISTORY STORE SHALL acquire the stock row lock (SQLite via BEGIN IMMEDIATE) and return the timezone-aware refreshed timestamp together with all cached dates in ascending order.