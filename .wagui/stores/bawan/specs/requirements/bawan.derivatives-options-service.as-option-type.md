---
id: bawan.derivatives-options-service.as-option-type
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Normalize option type to call or put
sources:
  - path: bawan-mcp/bawan/derivatives/options/service.py
    startLine: 53
    endLine: 59
    digest: sha256:e9b2e75ef86fd113af36637b0a1bd82114fdd0e0b55ab5fd5c3b5e61380aadcf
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

WHEN an option-type value is supplied, THE OPTIONS SERVICE SHALL normalize 'call'/'c' to 'call' and 'put'/'p' to 'put' (case- and whitespace-insensitive), raising ValueError for anything else.