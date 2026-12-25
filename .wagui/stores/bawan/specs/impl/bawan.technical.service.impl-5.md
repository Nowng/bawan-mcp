---
id: bawan.technical.service.impl-5
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Run the support/resistance implementation
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 317
    endLine: 319
    digest: sha256:82119da6f25dc837f4919f40c111450919727bee98be28c2f9bba1eb693a979e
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

Fetches the prepared frame and returns the levels result via the _levels helper.