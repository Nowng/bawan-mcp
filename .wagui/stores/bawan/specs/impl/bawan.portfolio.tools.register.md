---
id: bawan.portfolio.tools.register
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register portfolio tools with honest annotations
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

Registers the portfolio tools on the registrar with read-only/add/remove/clear annotations, registering portfolio_optimize only when the portfolio-opt extra is importable (otherwise logging one warning), plus the portfolio://my-holdings resource.