---
id: bawan.technical-talib-tools.talib-available
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Probe TA-Lib extra availability
sources:
  - path: bawan-mcp/bawan/technical/talib_tools.py
    startLine: 78
    endLine: 84
    digest: sha256:6c7892c1218498fa19b0135b63179d0211af72b2aa15a3468dd38b98529b4bb3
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

Returns True when the optional indicators extra (TA-Lib) is importable and False otherwise; the registration wiring uses this probe to skip TA-Lib tool registration when the extra is absent.