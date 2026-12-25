---
id: bawan.technical-talib-tools.technical-compute-indicator
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute a curated TA-Lib indicator over history
sources:
  - path: bawan-mcp/bawan/technical/talib_tools.py
    startLine: 319
    endLine: 452
    digest: sha256:7f9483e46cea797972c2bbacd1dd5c48474fea4cc21ea3511c1d9ee209d41c54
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
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN technical_compute_indicator is called with a curated indicator name, THE TA-LIB INDICATOR ENGINE SHALL validate the parameters against that indicator's spec, fetch at least 400 calendar days of OHLCV history so short day requests still clear the warmup floor, run the TA-Lib function with explicit effective parameters, and return full-length series aligned to dates with warmup positions null and per-output first_valid dates; unknown indicators, inapplicable parameters, missing or non-finite data, and insufficient history are all returned as status-error payloads.