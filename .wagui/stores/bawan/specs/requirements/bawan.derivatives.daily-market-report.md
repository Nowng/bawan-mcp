---
id: bawan.derivatives.daily-market-report
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Daily Market Report
sources:
  - path: bawan-mcp/bawan/derivatives/taifex/daily_market_report.py
    startLine: 53
    endLine: 103
    digest: sha256:6332fd55a675051cf1cb22389d02b408ae12141c9bfd628bf2c1620c0102678c
    certainty: static
  - path: bawan-mcp/bawan/derivatives/taifex/daily_market_report.py
    startLine: 107
    endLine: 169
    digest: sha256:b404e52f2d78163788f5a897c3a3da0acf16060a95d9a3e9b2e42bceb5f77b76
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

WHEN a caller queries the TAIFEX futures daily market report with an optional contract code, start/end date, and stock-futures resolution, THE BAWAN SERVER SHALL list available contracts when the contract is empty, resolve stock-futures codes to their contract set, fetch the report within the server's span limit, drop calendar spreads with no volume, cap output rows, and render per-day and per-month open/high/low/close, change, volume, settlement, open interest, and best bid/ask; WHEN a caller queries the TAIFEX options daily market report with an optional contract, expiry month, call/put filter, and limit, THE BAWAN SERVER SHALL list available contracts when the contract is empty, fetch the report within the server's span limit, filter by month and side, cap output rows or take each day's top rows by volume, and render per-contract open/high/low/close, volume, settlement, open interest, and best bid/ask.

Derives from twsemcp.tools.taifex.daily-market-report.get-daily-futures-market-report, twsemcp.tools.taifex.daily-market-report.get-daily-options-market-report