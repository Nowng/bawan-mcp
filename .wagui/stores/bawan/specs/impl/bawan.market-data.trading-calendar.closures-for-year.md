---
id: bawan.market-data.trading-calendar.closures-for-year
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.7
title: Fetch and cache yearly closure dates
sources:
  - path: bawan-mcp/bawan/market_data/trading_calendar.py
    startLine: 110
    endLine: 124
    digest: sha256:fd06f7094bf999cbd1b1d8a0893617b6656d257faeab0a21164b5f642b1268dd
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

Returns the cached set of closure dates for a Gregorian year, fetching the holidaySchedule rows from the TWSE API on first access (constructing a client if none was injected), classifying each row via the closure rule, and caching the result.