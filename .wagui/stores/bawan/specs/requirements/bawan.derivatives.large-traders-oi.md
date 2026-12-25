---
id: bawan.derivatives.large-traders-oi
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Large Traders OI
sources:
  - path: bawan-mcp/bawan/derivatives/taifex/large_traders_oi.py
    startLine: 53
    endLine: 85
    digest: sha256:e91def85c57ddd25e0dfce83bc69747b57c9e435d7279017ab28285d3c636441
    certainty: static
  - path: bawan-mcp/bawan/derivatives/taifex/large_traders_oi.py
    startLine: 89
    endLine: 126
    digest: sha256:34b7a8d60682a0aca6dd564e5a1f1647ba713b5e57fc1a12ffe9b7eaa62a1aa0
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

WHEN a caller requests top-5/top-10 large traders' net open interest for futures contracts (default TX, any date range up to one month, defaulting to the latest trading day), THE BAWAN SERVER SHALL fetch the TAIFEX large-traders futures page, filter locally by contract, and RETURN per-day, per-expiry-month top-5 and top-10 long/short positions split by trader type plus total market OI, capped at 300 rows; IF the contract argument is empty it SHALL list available contract codes and IF the API fails it SHALL raise a ToolError; WHEN a caller requests top-5/top-10 large traders' net open interest for options contracts (default TXO, any date range up to one month, optional 買權/賣權 filter, defaulting to the latest trading day), THE BAWAN SERVER SHALL fetch the TAIFEX large-traders options page, filter locally by contract and call/put side, and RETURN per-day, per-expiry-month positions split by trader type plus total market OI, capped at 300 rows; IF the contract argument is empty it SHALL list available contract codes and IF the API fails it SHALL raise a ToolError.

Derives from twsemcp.tools.taifex.large-traders-oi.get-large-traders-futures-oi, twsemcp.tools.taifex.large-traders-oi.get-large-traders-options-oi