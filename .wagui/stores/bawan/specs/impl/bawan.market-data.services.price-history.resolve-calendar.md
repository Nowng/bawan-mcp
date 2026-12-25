---
id: bawan.market-data.services.price-history.resolve-calendar
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Resolve the trading calendar
sources:
  - path: bawan-mcp/bawan/market_data/services/price_history.py
    startLine: 101
    endLine: 108
    digest: sha256:e9f3c97f6fbe6571b7d195f128f164834756f6cb41215afa477fc41fb2068ef7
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

Returns the injected calendar when provided; otherwise builds a TWSETradingCalendar lazily once per service instance so its per-year closure cache persists.