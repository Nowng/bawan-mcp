---
id: bawan.marketdata.company-financials
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Company Financials
sources:
  - path: bawan-mcp/bawan/market_data/company/financials.py
    startLine: 66
    endLine: 131
    digest: sha256:6ff6a3d49d42cf443ea88c4534c15e3c2bcc5da1b099cd387952c77e84a00d9d
    certainty: static
  - path: bawan-mcp/bawan/market_data/company/financials.py
    startLine: 66
    endLine: 131
    digest: sha256:6ff6a3d49d42cf443ea88c4534c15e3c2bcc5da1b099cd387952c77e84a00d9d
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

WHEN a caller requests the profitability analysis summary, THE BAWAN SERVER SHALL fetch the t187ap17_L dataset, sort it by the selected field and direction (numeric fields ranked with missing/N/A values treated as negative infinity), apply limit/offset pagination capped at 100 rows, and RETURN a formatted page of revenue, margin, and net-margin figures or an out-of-range message when the offset exceeds the data; WHEN the BAWAN SERVER is initialized, THE BAWAN SERVER SHALL register the company financials tool suite (earnings forecast achievement, audit variance, profitability analysis, supervisor acknowledgment) via the company tool factory and define the profitability analysis summary tool with sorting and pagination, using an injected API client or a singleton API client.

Derives from twsemcp.tools.company.financials.get-company-profitability-analysis-summary, twsemcp.tools.company.financials.register-tools