---
id: bawan.derivatives.options.live-source.fetch-txo-settlements
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Fetch FinMind TXO settlement rows
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 159
    endLine: 238
    digest: sha256:38b676456420bed886ebf98ef197f58538037bc8155aa73d6d38e758642615d0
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

WHEN fetching TXO settlements for a trade date, THE OPTIONS LIVE SOURCE SHALL query the FinMind dataset with a bearer token through the resilient HTTP client, keep only rows whose contract_date matches the requested token and carry a valid call/put type, a positive price (settlement preferred, close as fallback), and a positive strike, and return them as iv_surface rows; it raises ValueError for a malformed token and RuntimeError when the token is absent or the API does not return status 200.