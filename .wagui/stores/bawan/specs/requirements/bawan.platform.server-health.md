---
id: bawan.platform.server-health
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Serve a dependency-free health endpoint
sources:
  - path: bawan-mcp/bawan/platform/server.py
    startLine: 61
    endLine: 62
    digest: sha256:a7416ccd5bf6def7b2df5564d3cbf35dce89a0ec78e8f1ad55ff402d36c6d10c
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

WHEN an HTTP GET request reaches the /health endpoint, THE BAWAN SERVER SHALL respond with plain text "ok" without calling any upstream data source, so container health checks stay green even when an upstream source is down.

Derives from twsemcp.server.health