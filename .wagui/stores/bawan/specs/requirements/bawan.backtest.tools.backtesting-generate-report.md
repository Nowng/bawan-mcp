---
id: bawan.backtest.tools.backtesting-generate-report
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Generate an HTML backtest report
sources:
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 118
    endLine: 167
    digest: sha256:faa919ff28d78044630e6f75947d1972b0a41d68873401c164d544325594f00e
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

WHEN a caller requests a backtest report, THE GENERATE-REPORT TOOL SHALL run the backtest via the backtesting service, write a self-contained HTML report under the caller-supplied out_dir (default "reports"), and RETURN concise stats plus the report path; IF any step raises, THEN it SHALL RETURN an error payload.