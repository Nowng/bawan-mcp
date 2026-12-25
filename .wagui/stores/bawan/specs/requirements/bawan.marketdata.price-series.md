---
id: bawan.marketdata.price-series
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Price Series
sources:
  - path: bawan-mcp/bawan/market_data/services/price_series.py
    startLine: 114
    endLine: 127
    digest: sha256:ea44e06f1a4fc362a1c904e017a527b3778f0b2e6bc03084133ee68b702fc36a
    certainty: static
  - path: bawan-mcp/bawan/market_data/services/price_series.py
    startLine: 79
    endLine: 102
    digest: sha256:4b89dd69ac25ec530feefc0521d03c252193524487c8b27570ab0c67849e368d
    certainty: static
  - path: bawan-mcp/bawan/market_data/services/price_series.py
    startLine: 105
    endLine: 111
    digest: sha256:b6c7ca8c36e0d8ccada754027b21c83f4092b877012e9fc9c9ec6a69a08a69a9
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a price series is backward-adjusted for ex-rights events, THE PRICE SERIES SERVICE SHALL multiply each bar before an event's day by that event's factor, leaving bars unaffected by any event unchanged and scaling open/high/low/close of the rest; WHEN a daily price series is requested for a stock over a list of months, THE PRICE SERIES SERVICE SHALL detect the market from the newest month with trades (listed first, then OTC), fetch all months via the detected market's fetcher, and return the market, name, and day-sorted bars, or empty market/name/bars when the stock trades on neither market; WHEN ex-rights events are requested for a stock between start and end, THE PRICE SERIES SERVICE SHALL return the stock's ex-right/ex-dividend results from the listed or OTC source according to market, keeping only rows with the stock's code and both close_before and reference prices, sorted by day.

Derives from twsemcp.services.price-series.adjust-bars, twsemcp.services.price-series.fetch-daily-bars, twsemcp.services.price-series.fetch-exright-events