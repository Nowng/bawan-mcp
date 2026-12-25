---
id: bawan.derivatives.options.live-source.resolve-finmind-token
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Resolve the FinMind API token from the environment
sources:
  - path: bawan-mcp/bawan/derivatives/options/live_source.py
    startLine: 154
    endLine: 156
    digest: sha256:22e2c2e8c6fa2a8cbb8e476b5554dc01861188ccb1197b65e5871a7dcace70a5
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

Reads the FINMIND_API_TOKEN environment variable and returns its stripped value, or None when unset or blank.