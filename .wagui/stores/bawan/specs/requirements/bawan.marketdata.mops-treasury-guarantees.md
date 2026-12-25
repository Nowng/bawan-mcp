---
id: bawan.marketdata.mops-treasury-guarantees
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: MOPS Treasury Guarantees
sources:
  - path: bawan-mcp/bawan/market_data/mops/treasury_guarantees.py
    startLine: 82
    endLine: 122
    digest: sha256:3b61f113def64a22dd42204365e93abf32d6a33c0b7ed3dc340342d6883caf2f
    certainty: static
  - path: bawan-mcp/bawan/market_data/mops/treasury_guarantees.py
    startLine: 36
    endLine: 78
    digest: sha256:b00de386f87eac930dc4b123b1af88235bb20290af8811f9c4da6e34e979d765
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

WHEN a caller queries a company's endorsement-guarantee and fund-lending balances with a stock code and optional year and month, THE BAWAN SERVER SHALL require year and month together (or both empty for the latest month), POST the MOPS legacy page, and render the company's tables, or report no data or raise when the page is not the expected response; WHEN a caller queries treasury-stock (庫藏股) buybacks for a market over a board-resolution date range, optionally filtered by stock code, THE BAWAN SERVER SHALL default the range to the last 90 days and render each case with resolution date, purpose, amount cap, planned shares, price range, buyback period, completion status, and bought shares/amount when execution has begun.

Derives from twsemcp.tools.mops.treasury-guarantees.get-company-lending-and-guarantees, twsemcp.tools.mops.treasury-guarantees.get-treasury-stock-buybacks