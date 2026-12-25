---
id: bawan.market-data.services.price-history.commit-history
type: requirement
ears: event
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Commit a validated snapshot by generation
sources:
  - path: bawan-mcp/bawan/market_data/services/price_history.py
    startLine: 170
    endLine: 178
    digest: sha256:55b644b17dd1639f9b4a2113b89099a456c96b9ef99573310bc44ae0e964cd17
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

WHEN a validated frame is ready, THE PRICE HISTORY SERVICE SHALL commit it through the history store under its reserved generation and report whether the commit was accepted.