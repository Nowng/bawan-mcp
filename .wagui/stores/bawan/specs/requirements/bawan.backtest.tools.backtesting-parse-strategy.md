---
id: bawan.backtest.tools.backtesting-parse-strategy
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Parse a natural-language strategy description
sources:
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 368
    endLine: 390
    digest: sha256:cf36247fbe2e746f16111e40664f98eef8603cdb61d604f4061a592ba1fc7872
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

WHEN a caller submits a natural-language strategy description, THE PARSE-STRATEGY TOOL SHALL parse it into a strategy type and parameters using the configured BYOK LLM when available and degrading to zero-dependency keyword parsing otherwise, then validate the result and report success or a fallback to defaults.