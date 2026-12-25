---
id: bawan.market-data.trading.market.register-tools
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register market trading tools on the MCP instance
sources:
  - path: bawan-mcp/bawan/market_data/trading/market.py
    startLine: 113
    endLine: 359
    digest: sha256:bb021234857ad5788b51dbf43f0d635bdacfb2fa20fb099179f5e7fbc97dfac9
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

Resolves the TWSE API client (given or singleton) and registers the custom trading tools plus all P3E and extra list-tool specs on the FastMCP instance.