---
id: bawan.derivatives.intraday
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Futures Intraday Bars
sources:
  - path: bawan-mcp/bawan/derivatives/taifex/intraday.py
    startLine: 47
    endLine: 70
    digest: sha256:17dc494b933c3455ed91316cb06db868b759e704bf90009a63904e0eb4195a10
    certainty: static
  - path: bawan-mcp/bawan/derivatives/taifex/intraday.py
    startLine: 107
    endLine: 200
    digest: sha256:cd8ab5edc9abca25366feaa8fe1754601fa915a6f3ce48415c7efc325fc47445
    certainty: static
  - path: bawan-mcp/bawan/derivatives/taifex/intraday.py
    startLine: 38
    endLine: 40
    digest: sha256:a66ea86565390aee5a131a6628775748450330b619070209536399474714556e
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

WHEN chronologically ordered ticks are bucketed over an interval window, THE BAWAN SERVER SHALL build OHLCV bars aligned to the session start minute, updating high, low, close, and volume per bucket, and SHALL treat the closing call-auction print exactly at session end (13:45:00) as closing the last bar instead of opening a one-trade bar of its own; WHEN a caller requests a futures contract's intraday price action (default TX, any of the last 30 trading days, 1/5/15/30/60-minute bars, day/night/all session, optional expiry month), THE BAWAN SERVER SHALL aggregate TAIFEX per-trade tick data into per-session OHLCV bars and RETURN open/high/low/close with times, swing, VWAP, total contracts and trades, the three busiest bars, and every bar (capped at 300); IF the requested date is outside the 30-trading-day window it SHALL raise a ToolError, IF the contract is a stock/ETF code it SHALL resolve to the stock-futures contract with the most trades that day, and IF no expiry month is given it SHALL default to the highest-volume month; THE BAWAN SERVER SHALL classify a futures tick timestamp (HHMMSS) as the day session when its minute-of-day falls within 08:45–13:45 and as the night session otherwise.

Derives from twsemcp.tools.taifex.intraday.build-bars, twsemcp.tools.taifex.intraday.get-futures-intraday, twsemcp.tools.taifex.intraday.session-of