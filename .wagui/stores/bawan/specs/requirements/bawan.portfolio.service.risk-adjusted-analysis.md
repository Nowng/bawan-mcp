---
id: bawan.portfolio.service.risk-adjusted-analysis
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Run a risk-adjusted analysis with P&L
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 393
    endLine: 411
    digest: sha256:8af889e158d61be1de461078958409177e31f53304ea2ae8f4eac71c79191741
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

WHEN a risk-adjusted analysis is requested for a ticker, THE PORTFOLIO SERVICE SHALL normalize the ticker, delegate the computation to the analysis module, and attach the existing-position P&L block when the portfolio holds that ticker.