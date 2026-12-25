---
id: bawan.marketdata.realtime-quote
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query real-time quotes
sources:
  - path: bawan-mcp/bawan/market_data/realtime/stock_info.py
    startLine: 17
    endLine: 93
    digest: sha256:848e834bf59c725962523206b932ffd2152c851a992aa708fe1666a5c517a909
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

WHEN a caller queries real-time quotes for a list of stock codes, THE BAWAN SERVER SHALL fetch the MIS quote API for the listed codes, retry unmatched codes with the OTC prefix, and render each found security with last price, open/high/low/previous close, volume, computed change and percent change, limit-up/down, best bid/ask ladder, and timestamp, or report that no quote data exists.

Derives from twsemcp.tools.realtime.stock-info.get-realtime-quote