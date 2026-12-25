---
id: bawan.marketdata.tpex-daily-quotes
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch OTC daily quotes for a day
sources:
  - path: bawan-mcp/bawan/sources/tpex/daily_quotes.py
    startLine: 62
    endLine: 97
    digest: sha256:936eb964cf280e53b2b0979504374a8d618795c1b59ed98ce9ecf377822dbeb9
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

WHEN a caller requests the daily closing quotes of OTC securities (EW stocks and ETFs, AL everything, or an industry code) for a date, THE DAILY-QUOTES SOURCE SHALL fetch TPEx's afterTrading/otc reply, find columns by name and RETURN the day's quotes (close, published change string, OHLC, volume, value, transactions, last bid/ask) with the answered date and industry group, or None when TPEx has none (not a trading day). It raises UpstreamFormatError when the reply's shape or columns changed.

Derives from twsemcp.sources.tpex.daily-quotes.otc-daily-quotes