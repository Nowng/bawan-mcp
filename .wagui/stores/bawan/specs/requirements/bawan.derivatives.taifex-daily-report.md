---
id: bawan.derivatives.taifex-daily-report
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: TAIFEX Daily Report
sources:
  - path: bawan-mcp/bawan/sources/taifex/daily_report.py
    startLine: 73
    endLine: 97
    digest: sha256:2ddd5af7f19c7d4e3c5c3b23b6e699d7f312685bf223a439f6ae7c88e7001223
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/daily_report.py
    startLine: 100
    endLine: 124
    digest: sha256:32f706f1e42792db58d6a4c8b8d5ff1287a1a09f29b8a77a66aec6addd21c1bd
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

WHEN a caller requests every futures quote of a contract (or all contracts) between two dates, THE BAWAN SERVER SHALL POST the futDataDown page and RETURN one FuturesQuote per row — session, prices, change, volume, settlement, open interest and best bid/ask — or None when TAIFEX has none; changed columns raise UpstreamFormatError; WHEN a caller requests every option quote of a contract (or all contracts) between two dates, THE BAWAN SERVER SHALL POST the optDataDown page and RETURN one OptionQuote per row — strike, call/put side, prices, volume, settlement, open interest and best bid/ask — or None when TAIFEX has none; changed columns raise UpstreamFormatError.

Derives from twsemcp.sources.taifex.daily-report.futures-quotes, twsemcp.sources.taifex.daily-report.option-quotes