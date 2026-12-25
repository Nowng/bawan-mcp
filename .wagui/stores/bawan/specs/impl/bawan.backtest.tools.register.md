---
id: bawan.backtest.tools.register
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register backtesting tools under the extra gate
sources:
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 393
    endLine: 425
    digest: sha256:2858251561fadf032cf12f009beb9ac45bb1c58fec76b3246a79105630a4e6fa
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

Registers all 14 backtesting_* tools with read-only annotations when the [backtesting] extra (vectorbt) is installed; when the extra is missing, it registers zero tools and logs one clear warning instead of raising, so a base install boots without a traceback.