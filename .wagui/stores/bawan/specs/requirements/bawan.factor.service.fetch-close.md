---
id: bawan.factor.service.fetch-close
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch Close prices per factor ticker
sources:
  - path: bawan-mcp/bawan/factor/service.py
    startLine: 77
    endLine: 93
    digest: sha256:a8331521a5a64898859d926a1f1fecdb4695aa3e79715297fb57462b1e9c21f9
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

WHEN a factor panel is supplied, THE FACTOR SERVICE SHALL fetch each ticker’s Close price history over the panel’s date range from the market-data seam, skipping tickers without usable history and raising ValueError when no ticker has any price history.