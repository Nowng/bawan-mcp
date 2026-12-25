---
id: bawan.chips.tdcc-opendata
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch a stock's latest holding distribution
sources:
  - path: bawan-mcp/bawan/sources/tdcc/opendata.py
    startLine: 38
    endLine: 67
    digest: sha256:ee8134f8f5deaa8853376656b94cc0b7ac24d5bb9b2539e3e97db9b3da9f5f99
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

WHEN a caller asks for a security's holding-size distribution, THE OPENDATA SOURCE SHALL download TDCC's open-data 1-5 CSV (cached for an hour), parse the rows for that code and RETURN its date and holding levels, or None when the file has no rows for the code; it raises UpstreamFormatError on a changed header, a wrong-width row, or numbers or dates that no longer parse.

Derives from twsemcp.sources.tdcc.opendata.latest-distribution