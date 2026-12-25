---
id: bawan.market-data.services.price-history.get-price-history
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Refresh and return cached price history
sources:
  - path: bawan-mcp/bawan/market_data/services/price_history.py
    startLine: 180
    endLine: 227
    digest: sha256:e47e3cde1509c8272eb81213b4d88f74e8bc7629f474c17f48878357e5ebbf7f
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

WHEN a caller requests price history for a symbol and window, THE PRICE HISTORY SERVICE SHALL resolve the window to trading days, refresh the cached snapshot on expansion, provisional bars, or 24-hour age, and return the cached bars. IF the refresh is superseded by a newer request, THEN it raises ValueError asking for a retry; an entirely pre-listing range may legitimately return empty without setting freshness.