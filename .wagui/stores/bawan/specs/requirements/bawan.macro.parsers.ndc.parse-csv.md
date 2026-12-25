---
id: bawan.macro.parsers.ndc.parse-csv
type: requirement
ears: event
status: confirmed
nature: business
origin: inferred
confidence: 0.8
title: Parse one NDC data CSV into series
sources:
  - path: bawan-mcp/bawan/macro/parsers/ndc.py
    startLine: 27
    endLine: 55
    digest: sha256:a79ab789205b24485e669605d7aaa8b0143a0f5513f9d821d6e47beb1dc016ff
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

WHEN parsing one NDC data CSV, THE NDC PARSER SHALL require a Date first column, turn each remaining column into a monthly series coded with the file-stem prefix, and raise ParseError on a too-short file, an unexpected header, or a row without a parseable date.