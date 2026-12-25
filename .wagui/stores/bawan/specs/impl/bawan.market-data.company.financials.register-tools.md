---
id: bawan.market-data.company.financials.register-tools
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register company financials tools
sources:
  - path: bawan-mcp/bawan/market_data/company/financials.py
    startLine: 66
    endLine: 131
    digest: sha256:6ff6a3d49d42cf443ea88c4534c15e3c2bcc5da1b099cd387952c77e84a00d9d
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

Registers the company financials tools with the MCP instance: the profitability-analysis summary tool with its custom sorting and pagination, plus the P3E and extra company tools created from their specs against the shared TWSE API client.