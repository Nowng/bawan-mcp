---
id: bawan.market-data.history.price-history.configure
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Inject the price-history service instance
sources:
  - path: bawan-mcp/bawan/market_data/history/price_history.py
    startLine: 35
    endLine: 43
    digest: sha256:4417e5e664971307c71af308817e43f87522baa5cee003ac14fa1e0d2519ecff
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

Stores the injected PriceHistoryService in the module-level _service global; server assembly or tests construct the service and inject it here so the tool functions stay free of service-construction concerns.