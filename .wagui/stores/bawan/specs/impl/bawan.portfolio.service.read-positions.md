---
id: bawan.portfolio.service.read-positions
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Read positions in a read-only scope
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 243
    endLine: 249
    digest: sha256:10e26506ae0afff6a1f2fe7db7c3565d41fd248a73c8f40a6e11dc477a85a64a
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
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

Returns the portfolio's positions read in a read-only session scope, or an empty list when the portfolio does not exist.