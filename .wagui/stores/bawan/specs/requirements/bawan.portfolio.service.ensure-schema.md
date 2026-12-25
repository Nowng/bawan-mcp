---
id: bawan.portfolio.service.ensure-schema
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Create the portfolio schema lazily once
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 115
    endLine: 122
    digest: sha256:5f0b9fc5238aff47730e4ba6eeab0cac47b77144f7295d2fe4aefad89ceb9980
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

WHEN the first asynchronous call runs, THE PORTFOLIO SERVICE SHALL create the pf_portfolios and pf_positions schema exactly once, guarded by an asyncio lock and executed off the event loop.