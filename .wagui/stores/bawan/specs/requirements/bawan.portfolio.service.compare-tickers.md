---
id: bawan.portfolio.service.compare-tickers
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Run a portfolio-aware ticker comparison
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 319
    endLine: 335
    digest: sha256:0ac06e8d14880ffebed59fd4ed32ca1500aaf488eb3d34500537a3cfc506ae74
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

WHEN a ticker comparison is requested, THE PORTFOLIO SERVICE SHALL resolve the tickers (auto-filling from portfolio holdings when omitted), delegate the computation to the analysis module, and attach the portfolio context when auto-fill was used.