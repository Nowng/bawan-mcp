---
id: bawan.macro.parsers.securities.parse-securities
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Parse securities CSV into monthly series
sources:
  - path: bawan-mcp/bawan/macro/parsers/securities.py
    startLine: 105
    endLine: 166
    digest: sha256:9f872ac92378f9767e9a9c3d6525e958bbb54455bf1f99416b0ffdb2c2384585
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

WHEN the securities clearing-deposits CSV payload is parsed, THE SECURITIES PARSER SHALL normalize line endings and strip the BOM, require a header whose first column is 年月, parse every row merge-first, then re-parse with median-constrained minimum-cost splitting until the per-column medians stabilize (at most three rounds), and return one monthly Series per data column. IF the input is empty, the header is unexpected, a date is unparseable, or a row cannot be recomposed, THEN THE SECURITIES PARSER SHALL raise ParseError.