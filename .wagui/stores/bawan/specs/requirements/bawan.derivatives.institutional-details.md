---
id: bawan.derivatives.institutional-details
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Institutional Details
sources:
  - path: bawan-mcp/bawan/derivatives/taifex/institutional_details.py
    startLine: 91
    endLine: 107
    digest: sha256:81c0573c72dee404e14bf5b85d4a6797d7c05f0d7cf04074fdb9364fd79bb648
    certainty: static
  - path: bawan-mcp/bawan/derivatives/taifex/institutional_details.py
    startLine: 111
    endLine: 127
    digest: sha256:75d92f33f6a08ca606772c85cb34c06d9a3e550c7953091cd0aba3a7443d8f82
    certainty: static
  - path: bawan-mcp/bawan/derivatives/taifex/institutional_details.py
    startLine: 131
    endLine: 153
    digest: sha256:e5e7f7a0fca6fe366a6f557359ed583e76c9e45ec7ebd33e1a15950e6b02dc2a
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

WHEN a caller requests the three major institutional investors' trading and open interest per futures contract (optional contract code or Chinese name, defaulting to the latest trading day, span capped at 92 days), THE BAWAN SERVER SHALL fetch the futures contract positions and RETURN per-identity, per-contract trading lots, trading value in thousands of NTD, open-interest lots, and contract value; IF the API fails it SHALL raise a ToolError and IF a named contract matches nothing it SHALL reply listing the available contracts; WHEN a caller requests the three major institutional investors' trading and open interest per options contract with calls and puts combined (optional contract filter, defaulting to the latest trading day, span capped at 92 days), THE BAWAN SERVER SHALL fetch the options contract positions and RETURN per-identity, per-contract trading lots, trading value in thousands of NTD, open-interest lots, and contract value; IF the API fails it SHALL raise a ToolError and IF a named contract matches nothing it SHALL reply listing the available contracts; WHEN a caller requests the three major institutional investors' options positions split by CALL and PUT (optional contract and CALL/PUT filters, defaulting to the latest trading day, span capped at 92 days), THE BAWAN SERVER SHALL fetch the calls-and-puts positions and RETURN per-identity buy-side/sell-side trading lots, values in thousands of NTD, and open interest; IF the CALL/PUT filter yields no rows it SHALL report the empty result and IF the API fails it SHALL raise a ToolError.

Derives from twsemcp.tools.taifex.institutional-details.get-institutional-traders-by-futures, twsemcp.tools.taifex.institutional-details.get-institutional-traders-by-options, twsemcp.tools.taifex.institutional-details.get-institutional-traders-calls-puts