---
id: bawan.derivatives.taifex-client
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: TAIFEX Client
sources:
  - path: bawan-mcp/bawan/sources/taifex/helpers.py
    startLine: 72
    endLine: 100
    digest: sha256:b8cc65ef0cb29659c5c09c45e9770e3d2737865f60c407adcd3b478862939c8f
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/helpers.py
    startLine: 103
    endLine: 136
    digest: sha256:e9aba27e7794bd2c47fbb4aa4fb3df4eb3eca6aa1993ab9775231a759483f385
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/helpers.py
    startLine: 46
    endLine: 69
    digest: sha256:c7783ff1c1c84fc95c55827621413a636b9132cb33356c5fdef8f6b9647a9043
    certainty: static
  - path: bawan-mcp/bawan/sources/taifex/helpers.py
    startLine: 160
    endLine: 166
    digest: sha256:78d766595bf47aa46540f4cc3d3ff5da8b646e19cca2a6b63ae45d78d03da099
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

WHEN a TAIFEX download response body arrives, THE TAIFEX HELPER SHALL decode it as cp950 and return (header, data rows), returning None when the page is an HTML alert (rejected or out-of-range query, 'DateTime error') or holds no data rows, tolerating a one-column header/data length mismatch; WHEN TAIFEX data is requested for a period, THE TAIFEX HELPER SHALL run fetch for that range, or — with both dates empty — walk back from Taipei's today one day per request (up to LATEST_LOOKBACK_DAYS within LATEST_LOOKUP_BUDGET seconds) until a day has data, skipping days failing is_complete; it returns (data, period label, error or None); WHEN a download tool's start/end pair is checked, THE TAIFEX HELPER SHALL return the parsed dates when the start is not after the end and the span is within the tool's cap, otherwise RETURN the Chinese error message the tool should raise; WHEN stock-futures contracts for a stock code are requested, THE TAIFEX HELPER SHALL return the (contract, stock name) pairs from the SSFLists cache (six hours) whose StockCode matches, and RAISE ValueError when the list shape has changed.

Derives from twsemcp.utils.taifex.decode-and-parse-csv, twsemcp.utils.taifex.fetch-period, twsemcp.utils.taifex.parse-date-range, twsemcp.utils.taifex.stock-futures-contracts