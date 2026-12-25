---
id: bawan.derivatives.taifex-download
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Download and validate a TAIFEX CSV table
sources:
  - path: bawan-mcp/bawan/sources/taifex/download.py
    startLine: 26
    endLine: 42
    digest: sha256:0012591fb00ea9bb67b03d5ba261f5479c486978fdbb8208f3b4fbbac34fb6a3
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

WHEN a gateway requests a TAIFEX download page for a date range, THE BAWAN SERVER SHALL POST the page's form, decode the cp950 CSV, locate every required column by its header name and RETURN the column map with the rows — or None when TAIFEX has no data for the range; a missing required column or a row too short to hold it raises UpstreamFormatError.

Derives from twsemcp.sources.taifex.download.download-table