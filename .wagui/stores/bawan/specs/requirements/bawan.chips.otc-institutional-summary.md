---
id: bawan.chips.otc-institutional-summary
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Query OTC institutional buy/sell amounts
sources:
  - path: bawan-mcp/bawan/chips/otc_institutional_summary.py
    startLine: 32
    endLine: 55
    digest: sha256:5fa7a0f5b8dba535703f2b04450b976ff31046aa28a6a2c4291f5683559236d4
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

WHEN a caller queries the OTC market's overall three-major-institutional buy/sell amounts with an optional date, a day/week/month period, and a stocks/all scope, THE BAWAN SERVER SHALL fetch the summary for the latest or a past period and render foreign-and-mainland (with its two parts), investment-trust, dealer (with self and hedge), and three-institution-total buy, sell, and net amounts in hundred-millions of NTD, or report that no data exists.

Derives from twsemcp.tools.otc.institutional-summary.get-otc-institutional-summary