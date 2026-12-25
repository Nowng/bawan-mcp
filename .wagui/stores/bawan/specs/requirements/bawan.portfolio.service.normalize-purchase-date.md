---
id: bawan.portfolio.service.normalize-purchase-date
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Reattach UTC to naive purchase dates
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 150
    endLine: 158
    digest: sha256:61209506e4d06aa7a14f897eb9290396e5d6c7174776b42fcd34dd656e0b474f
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

WHEN a purchase date string is supplied, THE PORTFOLIO SERVICE SHALL parse it and re-attach UTC timezone information if naive, returning an aware ISO-format string so the ledger's earliest-date comparison never mixes naive and aware values.