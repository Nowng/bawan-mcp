---
id: bawan.technical.service.get-resample
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Resample daily history to a frequency
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 335
    endLine: 356
    digest: sha256:08c1bf9b263c943223250f5cad1f4bd58e6b467eb541cda58640ddb55586d94e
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

WHEN daily history is resampled to a requested frequency, THE TECHNICAL SERVICE SHALL fetch it over the window from end_date (or today) back settings.default_days and resample to freq-bar OHLCV, raising ValueError on an unsupported frequency, missing OHLCV columns, or an empty frame.