---
id: bawan.portfolio.service.autofill-tickers
type: requirement
ears: unwanted
status: confirmed
nature: business
origin: inferred
confidence: 0.8
title: Auto-fill tickers from portfolio holdings
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 289
    endLine: 297
    digest: sha256:78b64e5be8d2cf5bbda6580e22a6f28f336e95f53ded0af5d7b221180a7b8f96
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

IF the portfolio has no positions or fewer than two holdings, THEN THE PORTFOLIO SERVICE SHALL raise ValueError requiring explicit tickers or more positions; otherwise it returns the held tickers.