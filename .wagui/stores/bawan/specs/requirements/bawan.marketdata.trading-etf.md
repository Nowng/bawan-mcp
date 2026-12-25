---
id: bawan.marketdata.trading-etf
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch ETF regular-investment ranking
sources:
  - path: bawan-mcp/bawan/market_data/market/simple.py
    startLine: 69
    endLine: 72
    digest: sha256:649c9b5fb1e2271674a92aade86e6022904530b5020744a30fb0ceb1b97e69c3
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

WHEN a caller requests the ETF regular-investment account-count ranking, THE BAWAN SERVER SHALL fetch the TWSE ETFRank monthly report and RETURN the ranking table; IF no data is found it SHALL return an empty result.

Derives from twsemcp.tools.trading.etf.get-etf-regular-investment-ranking