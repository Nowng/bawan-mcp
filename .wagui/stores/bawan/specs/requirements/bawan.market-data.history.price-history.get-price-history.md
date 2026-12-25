---
id: bawan.market-data.history.price-history.get-price-history
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch one ticker's cached OHLCV history
sources:
  - path: bawan-mcp/bawan/market_data/history/price_history.py
    startLine: 67
    endLine: 78
    digest: sha256:3bd78d61b3805ab01cc7829670f0143944afa717cf70581290fde14510ce847d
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

WHEN a caller requests OHLCV price history for one ticker with optional start and end dates, THE PRICE HISTORY TOOL SHALL return the smart-cached history as a success payload, and IF the service is missing, the dates are invalid, or the fetch fails, THEN return a status-error dict instead of raising.