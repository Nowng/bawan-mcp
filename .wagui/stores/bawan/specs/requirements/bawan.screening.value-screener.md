---
id: bawan.screening.value-screener
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Value Screener
sources:
  - path: bawan-mcp/bawan/screening/value_tools.py
    startLine: 211
    endLine: 269
    digest: sha256:dff4b0f82cffb2807db4b93311c70fc2646d6a96709eae1bfb12645f4774a62b
    certainty: static
  - path: bawan-mcp/bawan/screening/value_tools.py
    startLine: 152
    endLine: 207
    digest: sha256:2a347ee3deb42aad2355d4107c29754460251e59b4ce51b4be221f639ad7dc3f
    certainty: static
  - path: bawan-mcp/bawan/screening/value_tools.py
    startLine: 139
    endLine: 144
    digest: sha256:8ba8e11b7a907227c430d226fccbd5293a57de67f0088631990c3ffa306f56ad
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

WHEN asked for a stock's industry peers, THE PEER-COMPARISON TOOL SHALL list the same-industry listed and OTC companies from the latest snapshot with industry medians for P/E, P/B, and yield, the stock's rank per metric (peers having it), and a peer list that always includes the stock even past the limit — as text and structured content; IF the code has no industry or no peer data exists, THEN raise a ToolError; WHEN screening stocks by P/E range, P/B cap, yield floor, and optional market or industry (including same-industry-as-a-code), THE SCREENER TOOL SHALL filter the latest trading day's snapshot — a stock with a null metric is excluded once that metric is conditioned on — sort and page the matches (up to 500 rows), and return them with the pre-pagination total as text and structured content; IF the reference code has no industry, THEN raise a ToolError; WHEN sorting stock rows by a chosen metric, THE SORTER SHALL order stocks having the metric by that metric (descending for yield, change, volume; ascending for pe, pb) and place stocks whose metric is null at the end.

Derives from twsemcp.tools.analytics.screening.get-industry-peers, twsemcp.tools.analytics.screening.get-stock-screener, twsemcp.tools.analytics.screening.sort-rows