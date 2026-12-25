---
id: bawan.derivatives.margin
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Futures & Options Margins
sources:
  - path: bawan-mcp/bawan/derivatives/taifex/margin.py
    startLine: 19
    endLine: 54
    digest: sha256:bd2f96f40107abda9a80a42f07b9bfbab2fc52e9a83addf413688d2eea2eba92
    certainty: static
  - path: bawan-mcp/bawan/derivatives/taifex/margin.py
    startLine: 58
    endLine: 97
    digest: sha256:8a25841fa6752e28456ecddc80438c38ae666c22af06810718cf24e41abffd45
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests index-class futures/options margin requirements, THE BAWAN SERVER SHALL fetch TAIFEX's IndexFuturesAndOptionsMargining feed and RETURN each product's clearing, maintenance, and initial margin amounts (NT dollars) under a dated header; IF a contract name is given it SHALL filter by substring and, when nothing matches, list the available product names; IF the feed is empty or not a list it SHALL return the no-data message; WHEN a caller requests stock futures margin requirements, THE BAWAN SERVER SHALL fetch TAIFEX's SingleStockFuturesMargining feed and RETURN each contract's group level and clearing/maintenance/initial margin rates under a dated, counted header; IF a stock code or contract code is given it SHALL match the underlying security code exactly or the contract code case-insensitively, and when nothing matches it SHALL say so; IF the feed is empty or not a list it SHALL return the no-data message.

Derives from twsemcp.tools.taifex.margin.get-index-futures-margin, twsemcp.tools.taifex.margin.get-stock-futures-margin