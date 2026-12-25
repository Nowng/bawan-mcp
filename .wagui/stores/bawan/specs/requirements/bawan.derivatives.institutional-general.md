---
id: bawan.derivatives.institutional-general
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Fetch combined futures+options institutional totals
sources:
  - path: bawan-mcp/bawan/derivatives/taifex/institutional_general.py
    startLine: 30
    endLine: 61
    digest: sha256:070d3f20a9729bd2ccbc884db87b0d898695ae9b10be420f2d81d2440c09c15e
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

WHEN a caller requests the three major institutional investors' combined futures-plus-options overall trading totals (defaulting to the latest trading day, range capped at 92 days within ~3-year retention), THE BAWAN SERVER SHALL fetch the TAIFEX total-table source and RETURN per-day, per-identity trading lots and value (long/short/net), open-interest lots, and contract value in millions of NTD, capped at 300 output rows; IF the API fails it SHALL raise a ToolError and IF no rows exist it SHALL report the range may exceed the retention.

Derives from twsemcp.tools.taifex.institutional-general.get-institutional-general