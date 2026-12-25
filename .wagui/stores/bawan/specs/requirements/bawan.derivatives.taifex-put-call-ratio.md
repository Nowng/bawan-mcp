---
id: bawan.derivatives.taifex-put-call-ratio
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch Put/Call ratios for a date range
sources:
  - path: bawan-mcp/bawan/sources/taifex/put_call_ratio.py
    startLine: 35
    endLine: 50
    digest: sha256:e16e2930c09e4024aba01830441ed545a2fdf6ef2c6f147b0f2e3a2333bbf157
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
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests the Put/Call Ratio data between two dates, THE PUT-CALL-RATIO SOURCE SHALL download TAIFEX's pcRatioDown table for the range and RETURN one record per trading day with put/call volumes, their ratio, open interest and its ratio, or None when TAIFEX has none for the range (including a range it rejects).

Derives from twsemcp.sources.taifex.put-call-ratio.put-call-ratios