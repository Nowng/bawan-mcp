---
id: bawan.derivatives.taifex-large-traders
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: TAIFEX Large Traders
sources:
  - path: bawan-mcp/bawan/sources/taifex/large_traders.py
    startLine: 64
    endLine: 66
    digest: sha256:ebd5063f0cc14840762a7de099fc9c4c88047c7f5935c0d5bc49c13c329f163e
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/large_traders.py
    startLine: 69
    endLine: 71
    digest: sha256:9ebbde7250d1c03053bd4daf43cd4e1efb24d68c6e5f4cca3343e50cfe830b19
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

WHEN a caller requests large-trader open interest for every futures commodity between two dates, THE BAWAN SERVER SHALL fetch largeTraderFutDown and RETURN the positions, or None when TAIFEX has none; WHEN a caller requests large-trader open interest for every option commodity between two dates, THE BAWAN SERVER SHALL fetch largeTraderOptDown and RETURN the positions with their call/put side, or None when TAIFEX has none.

Derives from twsemcp.sources.taifex.large-traders.futures-large-traders, twsemcp.sources.taifex.large-traders.option-large-traders