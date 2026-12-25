---
id: bawan.derivatives.options.tools.options-iv-surface
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Solve single-day IV surface across strikes
sources:
  - path: bawan-mcp/bawan/derivatives/options/tools.py
    startLine: 122
    endLine: 145
    digest: sha256:6ad60b596153fafb9673b643c9eaf8093175e25ee7f167f2f7d5c8b1d23b4ff4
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

WHEN a caller supplies a day's option quote rows and the futures price, THE IV SURFACE TOOL SHALL invert IV per row and summarize the surface (ATM, OI-weighted, and mean IV plus strike range), skipping unsolvable rows into a skipped list and returning an error only when no row solves.