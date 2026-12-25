---
id: bawan.research.providers.finmind.request-settings
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Assemble per-search HTTP settings
sources:
  - path: bawan-mcp/bawan/research/providers/finmind.py
    startLine: 80
    endLine: 91
    digest: sha256:4b9730d902eebd675439bb20ff8e43407479223073c402b43a4332b2d744aa71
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

Returns per-search HTTP settings: the platform's retry and rate-limit policy, the research circuit-breaker thresholds from ResearchSettings, and the adaptive per-query timeout.