---
id: bawan.portfolio.service-optimizer.optimize-portfolio
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Optimize portfolio weights for an objective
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

WHEN a caller requests portfolio optimization, THE PORTFOLIO OPTIMIZER SHALL validate the objective (max_sharpe, min_volatility, efficient_risk, hrp; efficient_risk additionally requires target_volatility), resolve the user's tickers, and merge their Close price history, requiring at least MIN_PRICES_ROWS rows after dropna. It dispatches to the matching optimizer and returns weights with diagnostics, resolved tickers, and the date window; an invalid objective, empty history, or insufficient rows raises ValueError.