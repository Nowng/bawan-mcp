---
id: bawan.derivatives-options-service.iv-near
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.7
title: Find nearest-strike IV for a surface point
sources:
  - path: bawan-mcp/bawan/derivatives/options/service.py
    startLine: 242
    endLine: 247
    digest: sha256:59b6ad87b4000ca973c2637ff503295515d66d731f2de10841daf6f0cf200676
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

Returns the implied volatility and strike of the contract whose strike is nearest to the reference price among contracts of the given option type, or (None, None) when no such contract exists.