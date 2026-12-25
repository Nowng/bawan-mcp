---
id: bawan.market-data.trading-calendar.schedule
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Return trading-day schedule frame
sources:
  - path: bawan-mcp/bawan/market_data/trading_calendar.py
    startLine: 126
    endLine: 136
    digest: sha256:d023024fcf09776a7db5927ff1af77117c667aed558b712178171d116d2c606f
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

WHEN a caller requests the trading schedule over [start_date, end_date], THE TWSE TRADING CALENDAR SHALL return a pandas-market-calendars-shaped DataFrame whose index holds the trading days (business days minus closure dates across all spanned years), and SHALL raise loudly on API failure rather than fall back silently to business days.