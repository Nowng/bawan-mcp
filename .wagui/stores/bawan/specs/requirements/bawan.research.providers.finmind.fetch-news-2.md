---
id: bawan.research.providers.finmind.fetch-news-2
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Expose single-code news accessor
sources:
  - path: bawan-mcp/bawan/research/providers/finmind.py
    startLine: 195
    endLine: 201
    digest: sha256:f4ae1c0750eb241c209b7716dc86ded06ac1b86cc709139af93b4ffab5fae070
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

WHEN a caller requests a single stock code's news, THE FINMIND PROVIDER SHALL fetch today's items for that code and RETURN them with the same mapping as search.