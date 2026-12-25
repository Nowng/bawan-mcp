---
id: bawan.technical-talib-tools.technical-indicator-info
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Catalog TA-Lib functions and curated subset
sources:
  - path: bawan-mcp/bawan/technical/talib_tools.py
    startLine: 271
    endLine: 316
    digest: sha256:06880ac3239c77a2e39c5945174d4c599989d373be408d91458961d1b42a09de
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

WHEN technical_indicator_info is called, THE TA-LIB INDICATOR ENGINE SHALL return every TA-Lib group and function — optionally filtered to one group — marking which functions are curated for compute with their required inputs, outputs, default parameters, and minimum-bar warmup floor, plus the unified ddof policy; any failure is returned as a status-error payload.