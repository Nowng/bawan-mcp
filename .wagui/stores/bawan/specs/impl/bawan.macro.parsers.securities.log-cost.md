---
id: bawan.macro.parsers.securities.log-cost
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Score log deviation of value from median
sources:
  - path: bawan-mcp/bawan/macro/parsers/securities.py
    startLine: 39
    endLine: 43
    digest: sha256:5b8eddc4ec5f1441b6adb66941de5fa932885742a283463692be6d9ccb325b4f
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

Returns the log-scale deviation of a value from its column median, measured as |log10(|value|+1) - log10(|median|+1)| minus a tolerance of 1.0, floored at zero; returns 0.0 when either side is missing or the median is near zero.