---
id: bawan.portfolio.tools.optimizer-extra-available
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Probe portfolio-opt extra availability
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 441
    endLine: 445
    digest: sha256:25c74d4ae484c50d613bc399b95cfc933bc2950901f5658004120b211ed4e49c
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

Returns True when the portfolio-opt extra (pypfopt) is importable, mirroring backtest's availability guard for portfolio_optimize.