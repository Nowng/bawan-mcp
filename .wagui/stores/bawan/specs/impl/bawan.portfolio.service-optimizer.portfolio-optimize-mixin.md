---
id: bawan.portfolio.service-optimizer.portfolio-optimize-mixin
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Portfolio optimization mixin for the service
sources:
  - path: bawan-mcp/bawan/portfolio/service_optimizer.py
    startLine: 20
    endLine: 81
    digest: sha256:1c7a6c3bd75c4a3e5b9ab9f1ca1cf8e0cbf020f766fcfb82e2bd6d56b7109bdb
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

Mixin that provides optimize_portfolio to PortfolioService through multiple inheritance (following the backtest BacktestEngineMixin precedent); it imports no pypfopt directly — all optimization math is delegated to optimizer.py, which lazy-imports pypfopt so the extra's absence never breaks importing the module.