---
id: bawan.marketdata.macro-exchange-rates
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Query CBC daily inter-bank exchange rates
sources:
  - path: bawan-mcp/bawan/market_data/macro/exchange_rates.py
    startLine: 27
    endLine: 66
    digest: sha256:1e3bdc3ecf1d7020b3e5423e662e8f202a1c031f68d082d6192dd26e1420bfc1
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

WHEN a caller queries central-bank daily inter-bank exchange rates with optional start/end dates and a comma-separated currency filter, THE BAWAN SERVER SHALL return the selected currencies' daily rates — defaulting to the last 10 days when no start date is given and capping any range at the last 120 trading days — or a not-found message when no data or no matching currencies exist.

Derives from twsemcp.tools.macro.exchange-rates.get-exchange-rates