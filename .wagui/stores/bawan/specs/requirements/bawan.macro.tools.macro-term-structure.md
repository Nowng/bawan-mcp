---
id: bawan.macro.tools.macro-term-structure
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Report the CBC interest-rate term structure
sources:
  - path: bawan-mcp/bawan/macro/tools.py
    startLine: 246
    endLine: 256
    digest: sha256:09b49c3797cee08ba12c274785bc8507c7d8ba7fbdba86f78b523e776b67819d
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

WHEN a caller requests the interest-rate term structure, THE TERM STRUCTURE TOOL SHALL return CBC curve levels (policy, call, commercial paper, loan, 10-year bond) with the long-short spread and inversion or extreme-compression flags as structured evidence.