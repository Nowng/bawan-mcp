---
id: bawan.research.config
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Normalize the SearXNG base URL
sources:
  - path: bawan-mcp/bawan/research/config.py
    startLine: 131
    endLine: 137
    digest: sha256:301fef732528599d0b115ddecaaf7bf040d0582a610572f87b5443dab5f456c5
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

WHEN a SEARXNG_BASE_URL value is provided, THE SETTINGS VALIDATOR SHALL strip whitespace and trailing slashes and pass None through; IF the value does not start with http:// or https://, THEN raise ValueError.

Derives from maverick.research.config.normalize-searxng-base-url