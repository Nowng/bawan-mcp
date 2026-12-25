---
id: bawan.macro.normalize.roc-year
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Convert ROC year to western year
sources:
  - path: bawan-mcp/bawan/macro/normalize.py
    startLine: 24
    endLine: 26
    digest: sha256:5865ae8b5f28112c0e2f1be81a199a0d637648285b36562ae2d6807adf1d5e84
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

Adds the 1911 ROC offset to a year below 1911; years already >= 1911 are treated as western and returned unchanged.