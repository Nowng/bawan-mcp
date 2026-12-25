---
id: bawan.research-loop.service.insert-research-experiment
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Insert experiment row and return its id
sources:
  - path: bawan-mcp/bawan/research_loop/service.py
    startLine: 204
    endLine: 206
    digest: sha256:0abba6bc34cc5ace64188f6de6662bc54f0ec2544051106d04bd5d504700219c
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

Inserts a research-experiment row from the given column values in the supplied session and returns the new primary key.