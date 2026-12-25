---
id: bawan.marketdata.warrants
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Warrant Data
sources:
  - path: bawan-mcp/bawan/market_data/trading/warrants.py
    startLine: 34
    endLine: 52
    digest: sha256:4af8ec2868c9c76ab673760c1004fce64dad40b637897640684e0899103507b5
    certainty: static
  - path: bawan-mcp/bawan/market_data/trading/warrants.py
    startLine: 56
    endLine: 69
    digest: sha256:a64e1e9bcdc7a180396a989f8e5845af2e47841d51328474de834b4fdc3e4b7b
    certainty: static
  - path: bawan-mcp/bawan/market_data/trading/warrants.py
    startLine: 73
    endLine: 76
    digest: sha256:2e2e4297672929530dfaae66ce743483890475b9fca509c202050631868a7475
    certainty: static
  - path: bawan-mcp/bawan/market_data/trading/warrants.py
    startLine: 80
    endLine: 88
    digest: sha256:a86bc706840a2665ce89c68cb2a3de63991e9b5009ae3ce5850da2617d3fa51f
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

WHEN a caller requests listed warrant basic information, THE BAWAN SERVER SHALL fetch t187ap37_L and RETURN either all fields for one warrant (when a code is given) or a paginated list of summary lines that omit the 備註 changelog column, because expanding all ~40,000 warrants would produce roughly 40 MB of output; IF no data is found the single-warrant mode SHALL return an empty result; WHEN a caller requests daily trading data for listed call/put warrants, THE BAWAN SERVER SHALL fetch t187ap42_L and RETURN either all fields for one warrant (when a code is given) or a paginated list of the daily records; IF no data is found the single-warrant mode SHALL return an empty result; WHEN a caller requests the listed warrant trader-count dataset, THE BAWAN SERVER SHALL fetch t187ap43_L and RETURN the records; IF no data is found it SHALL return an empty result; WHEN a caller requests yearly issuance statistics for listed call/put warrants (limit/offset paging), THE BAWAN SERVER SHALL fetch t187ap36_L and RETURN the paginated statistics records.

Derives from twsemcp.tools.trading.warrants.get-warrant-basic-info, twsemcp.tools.trading.warrants.get-warrant-daily-trading, twsemcp.tools.trading.warrants.get-warrant-trader-count, twsemcp.tools.trading.warrants.get-warrant-yearly-issuance-statistics