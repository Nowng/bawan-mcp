---
id: bawan.market-data.trading-calendar.to-plain-date
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Normalize calendar entry to plain date
sources:
  - path: bawan-mcp/bawan/market_data/trading_calendar.py
    startLine: 63
    endLine: 76
    digest: sha256:ec1e61fb4c476dc19035e20740272bcc2e7a22e2e194e91cfbc595c2784fb1bb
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

Normalizes a calendar-schedule index entry to a tz-naive date, handling pandas Timestamps (dropping tzinfo if present), datetime, and date values, and falling back to parsing other date-like inputs via pd.Timestamp.