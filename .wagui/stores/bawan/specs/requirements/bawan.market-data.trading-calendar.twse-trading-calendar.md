---
id: bawan.market-data.trading-calendar.twse-trading-calendar
type: requirement
ears: ubiquitous
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Provide TWSE trading-day calendar
sources:
  - path: bawan-mcp/bawan/market_data/trading_calendar.py
    startLine: 95
    endLine: 136
    digest: sha256:a04a012e021add20c698dd7707c81bc671910b0723781dfafdb2378148319bed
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

THE TWSE TRADING CALENDAR SHALL define trading days as Monday-Friday business days minus TWSE holidaySchedule closure dates, fetched lazily per Gregorian year and cached for the calendar instance's lifetime, reported in the Asia/Taipei market timezone.