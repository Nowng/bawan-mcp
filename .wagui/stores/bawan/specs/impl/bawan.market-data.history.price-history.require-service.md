---
id: bawan.market-data.history.price-history.require-service
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Require the injected price-history service
sources:
  - path: bawan-mcp/bawan/market_data/history/price_history.py
    startLine: 46
    endLine: 51
    digest: sha256:58cb6c17121c4204c52c80aad83049a1d08656eecafe549a63f6b98ea787043f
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

Returns the configured PriceHistoryService, raising a RuntimeError naming configure(service) when the service was never injected.