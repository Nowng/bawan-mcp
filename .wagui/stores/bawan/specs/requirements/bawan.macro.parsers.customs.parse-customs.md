---
id: bawan.macro.parsers.customs.parse-customs
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Parse customs import/export CSV into monthly series
sources:
  - path: bawan-mcp/bawan/macro/parsers/customs.py
    startLine: 19
    endLine: 47
    digest: sha256:2d6490e466a66fd755f64fee9527ce47a19f7688984b4033639e8a9759faa67c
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
---

WHEN a customs import/export CSV payload arrives (quoted CSV with BOM despite the .json URL), THE CUSTOMS PARSER SHALL normalize line endings, strip the BOM, drop blank rows, skip the 年度/月份/備註 columns, and RETURN one monthly Series per remaining numeric value column with dates built from ROC year and month. IF the payload has fewer than two rows, no value columns, a row shorter than the value column, or an unparseable date, THEN THE CUSTOMS PARSER SHALL raise ParseError.