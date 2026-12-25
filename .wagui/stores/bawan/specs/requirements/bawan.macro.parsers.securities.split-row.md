---
id: bawan.macro.parsers.securities.split-row
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Recompose CSV row fields into columns via DP
sources:
  - path: bawan-mcp/bawan/macro/parsers/securities.py
    startLine: 46
    endLine: 102
    digest: sha256:43a6d36c12d1c6409243f36aa0bdaf4ea5113e487cbf2f24a55da8c8d03ffe3b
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

WHEN given the raw fields of a securities CSV row, THE SECURITIES PARSER SHALL partition the value fields into exactly the expected number of comma-mergeable values, using the first valid merge-first parse without medians or the minimum log-cost parse with column medians (plus a tiny per-merge epsilon as tie-break). IF the row has too few fields or no valid partition exists, THEN THE SECURITIES PARSER SHALL raise ParseError.