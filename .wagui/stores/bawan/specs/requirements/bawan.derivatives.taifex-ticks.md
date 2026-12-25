---
id: bawan.derivatives.taifex-ticks
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: TAIFEX Ticks
sources:
  - path: bawan-mcp/bawan/sources/taifex/ticks.py
    startLine: 96
    endLine: 100
    digest: sha256:cf77870a5901b86ef6160106a97da7cec88dbca249018d0ead6f2d41aa56a832
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/ticks.py
    startLine: 72
    endLine: 93
    digest: sha256:ce850066c258fbc5b81fde8a63f1cc638859222c14581d9dcafda91bf4e0e32f
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/ticks.py
    startLine: 47
    endLine: 54
    digest: sha256:c28a55f7ccab266ac3187e0e469d675f3f07dca847b16f889b9d6c29b87c5bcb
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

WHEN a caller asks which futures products traded on a trading day, THE TICKS SOURCE SHALL return every distinct product code in that day's tick file, sorted; WHEN a caller asks for one futures contract's trades on a trading day, THE TICKS SOURCE SHALL return that contract's single-month trades in file order (night session, then day session), leaving calendar spreads out, and raise UpstreamFormatError when the header changed or a row does not read as numbers; WHEN a caller asks which trading days have futures tick data, THE TICKS SOURCE SHALL fetch TAIFEX's download page, extract the per-day zip links and RETURN the YYYYMMDD days newest-first, raising UpstreamFormatError when the page links no files at all (a redesigned page).

Derives from twsemcp.sources.taifex.ticks.products, twsemcp.sources.taifex.ticks.trades, twsemcp.sources.taifex.ticks.trading-days