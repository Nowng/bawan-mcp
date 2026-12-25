---
id: bawan.portfolio.service.resolve-tickers
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Resolve analysis tickers with auto-fill
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 337
    endLine: 358
    digest: sha256:76ef37e9c0a09e06994afdf158f47a8e590367627962dc4fa831b97589001806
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

WHEN the ticker list is omitted or empty, THE PORTFOLIO SERVICE SHALL auto-fill it from portfolio holdings and mark the context as portfolio-derived; otherwise it normalizes the supplied tickers and requires at least two of them.