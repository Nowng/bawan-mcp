---
id: bawan.portfolio.service.correlation-analysis
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.9
title: Run a portfolio-aware correlation analysis
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 301
    endLine: 317
    digest: sha256:4db063eaca08cfbb467bdedbd4304aeed7d735f7fdb532af8c895cf5c8576096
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

WHEN a correlation analysis is requested, THE PORTFOLIO SERVICE SHALL resolve the tickers (auto-filling from portfolio holdings when omitted), delegate the computation to the analysis module, and attach the portfolio context when auto-fill was used.