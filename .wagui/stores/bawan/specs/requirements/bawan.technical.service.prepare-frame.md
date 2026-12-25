---
id: bawan.technical.service.prepare-frame
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Merge indicator columns onto the OHLCV frame
sources:
  - path: bawan-mcp/bawan/technical/service.py
    startLine: 78
    endLine: 124
    digest: sha256:ddbf2857e2ce7299f96ccf5ba10653fd144209377b00aef4a31470c39920e418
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

WHEN a raw OHLCV frame is prepared, THE TECHNICAL SERVICE SHALL merge every indicator column this domain computes — rsi, macd, macd_signal, macd_hist, stoch_k, stoch_d, bb_mid, bb_upper, bb_lower, sma_short, sma_long, ema, and adx — onto the frame per the prepared-DataFrame contract, returning an empty frame unchanged.