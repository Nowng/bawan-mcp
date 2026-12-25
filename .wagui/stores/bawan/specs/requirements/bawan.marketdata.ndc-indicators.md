---
id: bawan.marketdata.ndc-indicators
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: NDC Indicators
sources:
  - path: bawan-mcp/bawan/sources/ndc/indicators.py
    startLine: 89
    endLine: 102
    digest: sha256:35a6ce98590888428bd83095aa5c9b90391e58ad8b28b5bf37264af97db6d7e4
    certainty: static
  - path: bawan-mcp/bawan/sources/ndc/indicators.py
    startLine: 69
    endLine: 86
    digest: sha256:f6d17ce16dd968cad8644c45c6e96ccd3aba3cc2830e9169b8ebd64fd57cc72a
    certainty: static
  - path: bawan-mcp/bawan/sources/ndc/indicators.py
    startLine: 105
    endLine: 109
    digest: sha256:d1cd2d70ee879631658f7b25b58034cc15b7df9328459341c9593dac371adb29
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

WHEN a caller requests one of the 國發會 business-cycle tables (signal, signal components, leading, coincident or lagging), THE BAWAN SERVER SHALL download the 6099 zip, read the matching UTF-8 CSV out of it and RETURN the monthly table, or None when its CSV has no rows; a download that is not a zip, a missing CSV or a changed layout raises UpstreamFormatError; WHEN an NDC monthly CSV is parsed, THE BAWAN SERVER SHALL return a MonthlyTable of year-month rows with one value per series column (None for "-" or empty), or None when the text has no data rows; a row width or a Date that is not YYYYMM raises UpstreamFormatError; WHEN a caller requests the 國發會 purchasing managers' indices, THE BAWAN SERVER SHALL download the 6100 CSV and RETURN its monthly Date, PMI and NMI table, or None when the CSV has no rows; a changed layout raises UpstreamFormatError.

Derives from twsemcp.sources.ndc.indicators.business-cycle, twsemcp.sources.ndc.indicators.monthly-table, twsemcp.sources.ndc.indicators.pmi