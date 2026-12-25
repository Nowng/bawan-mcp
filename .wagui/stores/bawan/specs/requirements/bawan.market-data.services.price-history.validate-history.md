---
id: bawan.market-data.services.price-history.validate-history
type: requirement
ears: unwanted
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Reject incomplete provider responses
sources:
  - path: bawan-mcp/bawan/market_data/services/price_history.py
    startLine: 135
    endLine: 168
    digest: sha256:746fda95d860242390e1e55040af91a6b9622d7f51a1ed2868017fb0eebb73d6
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

IF the provider response is empty or missing required columns, contains duplicate dates, drops required stored or completed-session dates, introduces dates outside the session set, or holds non-finite values, THEN THE PRICE HISTORY SERVICE SHALL reject the refresh so the cached snapshot is preserved.