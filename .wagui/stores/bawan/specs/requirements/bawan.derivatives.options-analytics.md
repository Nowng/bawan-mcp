---
id: bawan.derivatives.options-analytics
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Options Analytics
sources:
  - path: bawan-mcp/bawan/derivatives/taifex/options_analytics.py
    startLine: 14
    endLine: 110
    digest: sha256:428f9ca618313aaf80b164dabf4924aa3cf44dd876874c27a8f84851fb9d4672
    certainty: static
  - path: bawan-mcp/bawan/derivatives/taifex/options_analytics.py
    startLine: 81
    endLine: 110
    digest: sha256:5593b8f78b158692947ad4d5a3debf3fa80042abe032439a586858bf35f8d182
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

WHEN a caller requests daily options Delta values (default contract TXO, optional expiry month/week and 買權/賣權 filter), THE BAWAN SERVER SHALL fetch TAIFEX DailyOptionsDelta data and RETURN each strike's Delta and settlement date; IF the contract argument is empty it SHALL list available contract codes, IF the expiry month is empty it SHALL list available months for that contract, and IF no Delta data exists it SHALL report that no data was found; WHEN a caller requests TXO open-interest change, THE BAWAN SERVER SHALL fetch TAIFEX daily data and RETURN today's date and open interest, the previous trading day's date and open interest, and the change marked with an up/down/flat arrow; IF the feed is empty or malformed it SHALL report that no data was found.

Derives from twsemcp.tools.taifex.options-analytics.get-options-delta, twsemcp.tools.taifex.options-analytics.get-options-oi-change