---
id: bawan.derivatives-options-service.options-service
type: requirement
ears: ubiquitous
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Pure Black-76 options computation service
sources:
  - path: bawan-mcp/bawan/derivatives/options/service.py
    startLine: 62
    endLine: 269
    digest: sha256:36caa7ba4a0f4fddf03cfda47d59f0588384272c2c7eac61f46a893aecd750ea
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

THE OPTIONS SERVICE SHALL compute Black-76 implied volatility, analytic Greeks, and single-day IV surface summaries from caller-supplied option quotes and the underlying futures price, with no I/O or external data sources.