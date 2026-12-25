---
id: bawan.market-data.services.price-history.prepare-history
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Decide and reserve a history refresh
sources:
  - path: bawan-mcp/bawan/market_data/services/price_history.py
    startLine: 114
    endLine: 132
    digest: sha256:0c0743a396ca6aba8f1073f7f84f87313806233f1b4d2677dd80ad6492f7796e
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

WHEN the cached snapshot is stale (older than 24 hours or never refreshed), missing requested dates, or missing the current market date, THE PRICE HISTORY SERVICE SHALL reserve a new generation and return a HistoryRefresh spanning the union of requested and cached dates; otherwise it returns None so the cache is reused.