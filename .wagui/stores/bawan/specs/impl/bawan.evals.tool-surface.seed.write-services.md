---
id: bawan.evals.tool-surface.seed.write-services
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Create fixture watchlist and journal trades
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/seed.py
    startLine: 110
    endLine: 133
    digest: sha256:950078266e292124814d547426fbc7801b25b6614869ba50dc8450354d962188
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

Creates the 'Tech leaders' watchlist with its symbols and the four journal trades — including the closed NVDA trade — through the watchlist service and journal service.