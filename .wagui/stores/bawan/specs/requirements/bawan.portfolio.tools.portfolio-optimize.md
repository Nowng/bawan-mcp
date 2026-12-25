---
id: bawan.portfolio.tools.portfolio-optimize
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Optimize portfolio weights via PyPortfolioOpt
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 448
    endLine: 481
    digest: sha256:eaaf50e79b85deff37161e33b4746c4a347a968c1c6f7933a5fb4163fdedc0ef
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

WHEN a caller requests optimization, THE PORTFOLIO TOOL SHALL optimize long-only weights summing to 1 via PyPortfolioOpt for the given objective (max_sharpe, min_volatility, efficient_risk with target volatility, or hrp), using the given tickers or the portfolio's holdings (>= 2) within the ISO date bounds, returning the result with status success or error.