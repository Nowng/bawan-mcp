---
id: bawan.derivatives.options.live-source.positive-float
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Coerce a value to a positive float or None
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 143
    endLine: 151
    digest: sha256:3c02d24a790981f0927e26c29a59f2a1a7f6b68e1785efbd454966773eb04651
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

Converts a value to a finite positive float, returning None for None, booleans, non-numeric, non-finite, or non-positive inputs without raising, for use by the degradation chain.