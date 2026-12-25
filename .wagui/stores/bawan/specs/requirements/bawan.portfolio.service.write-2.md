---
id: bawan.portfolio.service.write-2
type: requirement
ears: event
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Run the clear-portfolio write transaction
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 234
    endLine: 237
    digest: sha256:a51179d98671d2ee26ec0adf1a0c3a5fecaede40882be9a7c283dcd935088f4a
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

WHEN the write phase of clearing runs, THE PORTFOLIO SERVICE SHALL lock the portfolio and delete all of its positions, returning the deleted row count.