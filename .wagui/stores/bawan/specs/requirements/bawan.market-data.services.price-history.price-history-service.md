---
id: bawan.market-data.services.price-history.price-history-service
type: requirement
ears: ubiquitous
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Own trading-day-aware price-history cache
sources:
  - path: bawan-mcp/bawan/market_data/services/price_history.py
    startLine: 61
    endLine: 227
    digest: sha256:0ec14dbdcae668662894e9d55833d2b0980f1210aed16557dcd5bf4a98ea100e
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

THE PRICE HISTORY SERVICE SHALL own the md_stocks/md_price_bars schema and the trading-day-aware price-history cache, reserving a generation before provider I/O and committing only a complete response that has not been superseded. Failures leave the prior bars and freshness intact, and a current market-date bar stays provisional until a later date's refresh.