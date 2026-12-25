---
id: bawan.marketdata.dividend-schedule
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch dividend and rights schedule
sources:
  - path: bawan-mcp/bawan/market_data/market/simple.py
    startLine: 49
    endLine: 60
    digest: sha256:070739e41fb96e6c99e84808db8a8edd8a9b56053925b9c2fb2d2bd89d342122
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

WHEN a caller requests the upcoming ex-dividend/ex-rights schedule, THE BAWAN SERVER SHALL fetch TWSE's TWT48U_ALL report and RETURN the ex-dividend and ex-rights dates with cash dividend and stock dividend rates; IF a stock code is given it SHALL return only that company's information, and IF no data is found it SHALL return an empty result.

Derives from twsemcp.tools.trading.dividend-schedule.get-dividend-rights-schedule