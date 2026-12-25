---
id: bawan.technical.config
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Technical Config
sources:
  - path: bawan-mcp/bawan/technical/config.py
    startLine: 49
    endLine: 51
    digest: sha256:66c7181ffa5e6bd4962c4014934abe126e545de1b67f599b7f2aa61528de36a5
    certainty: static
  - path: bawan-mcp/bawan/technical/config.py
    startLine: 54
    endLine: 56
    digest: sha256:4d494b6e6143beee133859d1d22e4ccc60a6a2dff1b16f033fd63dfd1adcc1e7
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

WHEN technical settings are requested, THE CONFIGURATION ACCESSOR SHALL return the process-wide cached TechnicalSettings singleton, constructing it from environment variables on first access via an lru_cache of size one; WHEN a test needs fresh technical settings, THE CONFIGURATION ACCESSOR SHALL clear the cached TechnicalSettings singleton so that the next access rebuilds it from the current environment.

Derives from maverick.technical.config.get-technical-settings, maverick.technical.config.reset-technical-settings