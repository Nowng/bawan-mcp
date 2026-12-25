---
id: bawan.chips.tpex-insti-summary
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch OTC institutional amounts for a period
sources:
  - path: bawan-mcp/bawan/sources/tpex/insti_summary.py
    startLine: 44
    endLine: 72
    digest: sha256:737d6486080de0ea66a613200e98b7f82fc2381dee8cf2dbd2f849b0ba25969d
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

WHEN a caller requests the OTC market's institutional buy / sell / net amounts for a Daily, Weekly or Monthly period containing a date (stocks or all securities), THE INSTI-SUMMARY SOURCE SHALL fetch TPEx's insti/summary reply, skip empty rows and RETURN each unit's amounts with the served date and subtitle ([] amounts for a period without data); it raises UpstreamFormatError when the reply's shape, columns or a row's width changed.

Derives from twsemcp.sources.tpex.insti-summary.otc-institutional-amounts