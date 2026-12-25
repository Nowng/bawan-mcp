---
id: bawan.market-data.trading.market.get-after-hours-trading
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Query after-hours pricing trading data
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 171
    endLine: 218
    digest: sha256:c658c2cf33383788c9bbc1cb3a8c1c8ae28fed34fdcc030725dccb7efdfc978e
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

WHEN a caller queries after-hours pricing trading, THE MARKET TRADING TOOL SHALL fetch BFT41U; with a stock code it returns that stock's trade price, volume, value, count, and bid/ask volumes (or a 無成交 status), otherwise it lists all traded stocks paged by limit/offset, reporting no-data or no-trades when applicable.