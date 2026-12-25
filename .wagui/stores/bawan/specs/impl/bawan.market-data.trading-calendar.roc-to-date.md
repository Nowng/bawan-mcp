---
id: bawan.market-data.trading-calendar.roc-to-date
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Convert ROC calendar date to Gregorian
sources:
  - path: bawan-mcp/bawan/market_data/trading_calendar.py
    startLine: 47
    endLine: 49
    digest: sha256:c2ffb6a54c08c9b60e3968a993abde30a42baf563af13439281b7354dc5429c6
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

Converts a 7-digit ROC calendar date string (e.g. '1160101') to a Gregorian date by adding 1911 to the ROC year and parsing the month and day.