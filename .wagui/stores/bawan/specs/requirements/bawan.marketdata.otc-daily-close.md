---
id: bawan.marketdata.otc-daily-close
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query OTC daily closing quotes
sources:
  - path: bawan-mcp/bawan/market_data/otc/daily_close.py
    startLine: 74
    endLine: 116
    digest: sha256:5eddaa6fffc15fa47e5a3cbed0462520359c442811ed737211b5aef6f3cbbfb5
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

WHEN a caller queries OTC daily closing quotes with an optional date, stock code, name keyword, limit and offset, THE BAWAN SERVER SHALL return the latest trading day's whole-market snapshot when no date is given, or a past date's stock-and-ETF quotes — expanding to all securities when a requested code is missing — noting that volume and value exclude fixed-price trades.

Derives from twsemcp.tools.otc.daily-close.get-otc-daily