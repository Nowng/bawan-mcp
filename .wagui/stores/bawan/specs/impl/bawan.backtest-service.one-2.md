---
id: bawan.backtest-service.one-2
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.7
title: Fetch one symbol's signals under the semaphore
sources:
  - path: bawan-mcp/bawan/backtest/service.py
    startLine: 412
    endLine: 423
    digest: sha256:c482e05f728990105d86bad2c91dab286bdc73a4479348fb64410882c6e7dcf4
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

Fetches one symbol's frame and entries/exits signals inside the combined portfolio path under the bounded semaphore, returning (symbol, close, entries, exits) or an error string on failure.