---
id: bawan.technical.resample-tools.technical-resample
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Resample daily OHLCV to weekly or monthly bars
sources:
  - path: bawan-mcp/bawan/technical/resample_tools.py
    startLine: 33
    endLine: 87
    digest: sha256:932f852cf5e3716357721d9b3e0091e90546aba6353d1295555ccc790c213bb5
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

WHEN the resample tool is called with a ticker symbol and frequency, THE TECHNICAL RESAMPLE TOOL SHALL delegate to the technical service to resample daily OHLCV history into weekly or month-end bars (Open=first, High=max, Low=min, Close=last, Volume=sum; periods without trading days dropped) and return a success payload with the upper-cased symbol, frequency, bar count, and bars. IF any exception occurs, THEN THE TECHNICAL RESAMPLE TOOL SHALL return an error payload instead of raising.