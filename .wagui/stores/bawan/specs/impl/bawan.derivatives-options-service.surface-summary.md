---
id: bawan.derivatives-options-service.surface-summary
type: impl-note
ears: null
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Summarize the IV surface statistics
sources:
  - path: bawan-mcp/bawan/derivatives/options/service.py
    startLine: 241
    endLine: 269
    digest: sha256:9ed8575d93132cc337d565b6a7ced6d7990e4399e1577ff3b27fab74a23d9d4e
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

Returns the IV surface summary: ATM call/put implied volatilities from the nearest same-type strikes, the mean IV, the open-interest-weighted IV (null when no OI data), and the min/max strikes.