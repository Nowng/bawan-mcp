---
id: bawan.marketdata.market-snapshot
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Market Snapshot
sources:
  - path: bawan-mcp/bawan/market_data/services/market_snapshot.py
    startLine: 127
    endLine: 137
    digest: sha256:a60511221854407fe62032800bb354949eae63618bf96665743038dea554eba6
    certainty: static
  - path: bawan-mcp/bawan/market_data/services/market_snapshot.py
    startLine: 115
    endLine: 124
    digest: sha256:05ff1ec8d782c87594a387e42ac956588e046ce8aa6f6937dcc06b23cefbad2d
    certainty: static
  - path: bawan-mcp/bawan/market_data/services/market_snapshot.py
    startLine: 97
    endLine: 107
    digest: sha256:9125bc067e6240d6095dae1dfbb289c23ee38b68bf6c42c03d06b9b4bab3623e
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

WHEN an industry's members are requested, THE MARKET SNAPSHOT SERVICE SHALL return the industry name and the codes of all listed and OTC stocks in that two-digit industry group, both markets sharing the same industry-code system; WHEN a company's industry is requested, THE MARKET SNAPSHOT SERVICE SHALL return the two-digit industry code from the TWSE company profile endpoint, falling back to scanning the TPEx industry table by company code, or None if neither has it; WHEN the market snapshot service is invoked for listed and/or OTC markets, THE MARKET SNAPSHOT SERVICE SHALL return per-code snapshots and each market's data date for the latest day with valuation data, fetching prices for the date the valuation actually served to avoid mixing days.

Derives from twsemcp.services.market-snapshot.industry-members, twsemcp.services.market-snapshot.industry-of, twsemcp.services.market-snapshot.market-snapshot