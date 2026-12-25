---
id: bawan.technical.resample.resample-ohlcv
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Resample a daily OHLCV frame to weekly or monthly bars
sources:
  - path: bawan-mcp/bawan/technical/resample.py
    startLine: 28
    endLine: 53
    digest: sha256:0b8b86905ada265d22b50ff5f95d36402c1550ef389ec1ec51bbb8db79ec89b7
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

WHEN resampling a daily OHLCV frame, THE OHLCV RESAMPLER SHALL aggregate each calendar bucket with Open=first, High=max, Low=min, Close=last, and Volume=sum, drop buckets with no trading data, and raise ValueError for an empty frame, missing OHLCV columns, or a frequency outside the weekly/month-end whitelist.