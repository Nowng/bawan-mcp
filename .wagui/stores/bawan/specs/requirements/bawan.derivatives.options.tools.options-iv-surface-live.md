---
id: bawan.derivatives.options.tools.options-iv-surface-live
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Fetch live TXO IV surface with provenance
sources:
  - path: bawan-mcp/bawan/derivatives/options/tools.py
    startLine: 148
    endLine: 179
    digest: sha256:d9c2064c37da111b9a5d3f9d7b9302e5ad37f92a82d0764218c65045124b867b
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

WHEN a caller requests the live IV surface for a trade date, THE LIVE IV SURFACE TOOL SHALL fetch FinMind TXO settlement prices and TAIFEX underlying futures prices (degrading to put-call parity for the futures price when unavailable), delegate the surface computation, and return the surface plus provenance; missing FinMind rows or an unresolvable futures price yield {"status": "error"}.