---
id: bawan.portfolio.tools.my-holdings-resource
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.9
title: Serve portfolio://my-holdings resource
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 484
    endLine: 506
    digest: sha256:e907a99ee280476b51df5171153c067deae930d1b887ee6c6ad38870f2d2562c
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

WHEN the portfolio://my-holdings resource is read, THE PORTFOLIO TOOL SHALL return JSON of the default portfolio's live-priced snapshot with URI, description, and JSON mime type, or a JSON error payload describing the failure.