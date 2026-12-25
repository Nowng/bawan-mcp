---
id: bawan.market-data.company.esg.register-tools
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register company ESG tools with the MCP instance
sources:
  - path: bawan-mcp/bawan/market_data/company/esg.py
    startLine: 61
    endLine: 155
    digest: sha256:4edb543283226ef4672d27eaebdef237a737478d6523c77521862af0c642939c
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

WHEN an MCP instance and optional TWSE API client are supplied, THE ESG TOOLSET SHALL register the company ESG tools — the three custom list-query tools plus the spec-driven P3E and EXTRA company tools — falling back to the singleton API client when none is injected.