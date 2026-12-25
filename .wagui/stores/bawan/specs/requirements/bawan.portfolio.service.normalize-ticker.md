---
id: bawan.portfolio.service.normalize-ticker
type: requirement
ears: unwanted
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Normalize and validate a ticker symbol
sources:
  - path: bawan-mcp/bawan/portfolio/service.py
    startLine: 127
    endLine: 135
    digest: sha256:1034179a0afe9e705689871601d0781c4d516671fb194cec93d290654cd1c1c6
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

IF a ticker symbol is empty or not purely alphanumeric after trimming and uppercasing, or longer than 10 characters, THEN THE PORTFOLIO SERVICE SHALL raise ValueError; otherwise it returns the normalized ticker.