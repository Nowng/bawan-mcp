---
id: bawan.macro.db.put-raw
type: requirement
ears: event
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Store the latest raw payload for a source key
sources:
  - path: bawan-mcp/bawan/macro/db.py
    startLine: 167
    endLine: 179
    digest: sha256:6f93387e19c45e1f3514366d0cb8a32aaf947f56446c6907a40e272f04bca132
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

WHEN a caller stores a raw payload for a source and key, THE MACRO DATABASE SHALL replace any previously stored payload and record the current UTC fetch time.