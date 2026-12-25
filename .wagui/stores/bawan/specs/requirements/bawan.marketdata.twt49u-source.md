---
id: bawan.marketdata.twt49u-source
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch ex-rights and ex-dividend results
sources:
  - path: bawan-mcp/bawan/sources/twse/twt49u.py
    startLine: 56
    endLine: 89
    digest: sha256:4d79761b5c234ef89abd09833c4ae34509089ddfd3135b3cf85a1c64e24f1ba0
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

WHEN a caller requests ex-rights / ex-dividend results between a start and end date (inclusive), THE EX-RIGHTS SOURCE SHALL fetch TWT49U and return every result with its reference prices, price limits, opening reference and last filed NAV/EPS, passing TWSE's own stat through when there is nothing to report. It raises UpstreamFormatError when the reply is malformed or a date column changed.

Derives from twsemcp.sources.twse.twt49u.exright-results