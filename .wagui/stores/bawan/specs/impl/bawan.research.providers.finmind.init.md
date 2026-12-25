---
id: bawan.research.providers.finmind.init
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Initialize provider without logging token
sources:
  - path: bawan-mcp/bawan/research/providers/finmind.py
    startLine: 62
    endLine: 74
    digest: sha256:c2bf65342b741e3a56e29324fea26c6623c68ea984abd329b55c75fb31ecb1c3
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

Constructs the provider with an API token and optional ResearchSettings, HttpSettings, and httpx transport overrides; the token is never logged (contract §7.1 redaction rule).