---
id: bawan.technical-talib-tools.indicator-spec
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define a curated indicator specification
sources:
  - path: bawan-mcp/bawan/technical/talib_tools.py
    startLine: 93
    endLine: 108
    digest: sha256:cf9d7be160f19851c0cc57571607b2f374cf48d1d8da343397940c21554082a8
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

Describes one curated TA-Lib function: frame-role inputs in TA-Lib positional order, output names, effective default parameters always passed explicitly, a tool-parameter-to-TA-Lib-kwarg map, and a warmup callable returning the minimum bar count for the given effective parameters.