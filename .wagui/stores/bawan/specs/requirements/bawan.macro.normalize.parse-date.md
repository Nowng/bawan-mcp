---
id: bawan.macro.normalize.parse-date
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Parse source dates to ISO, fail loud on garbage
sources:
  - path: bawan-mcp/bawan/macro/normalize.py
    startLine: 38
    endLine: 83
    digest: sha256:983b141c76deb08116d989e545d0d4e87041ec58b0f4755d972797bec952212a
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

WHEN given a date string from a TW government source, THE VALUE NORMALIZER SHALL parse it into ISO YYYY-MM-DD, handling ROC dates, slash/dash forms, yyyymmdd, yyyymm, cbc M/Q period strings, bare years, and 年月日 forms; missing markers yield None, day defaults to 01 when only year+month are present, and unparseable non-missing input raises ValueError.