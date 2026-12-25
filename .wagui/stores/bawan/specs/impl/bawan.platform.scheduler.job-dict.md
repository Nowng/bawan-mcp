---
id: bawan.platform.scheduler.job-dict
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Render a job record as a JSON-safe dict
sources:
  - path: bawan-mcp/bawan/platform/scheduler.py
    startLine: 196
    endLine: 206
    digest: sha256:46c974d38f5fb88b894f10e55d24e4acf329260fb950565b65f04f337aec2e54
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

Renders a job record as a JSON-safe dict of its name, task, cron, args, status, last run, last error, and run count.