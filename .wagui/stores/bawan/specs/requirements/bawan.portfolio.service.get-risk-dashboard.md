---
id: bawan.portfolio.service.get-risk-dashboard
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Build the portfolio risk dashboard
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 415
    endLine: 419
    digest: sha256:0ca703491f48d48f6b57730a75a6dcf1704bc753491b8e9f7f51194c6a2b54c7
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

WHEN the risk dashboard is requested, THE PORTFOLIO SERVICE SHALL read the portfolio positions, fetch their quotes, and delegate dashboard assembly to the risk service module.