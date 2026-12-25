---
id: bawan.backtest.screener-bridge.impl-1
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: 選股→回測橋接實作：run_screener_backtests＋工具壳
sources:
  - path: bawan-mcp/bawan/backtest/service_screener_bridge.py
    startLine: 146
    endLine: 231
    digest: sha256:b933a8f9e9b433ca4590d1b4772c00738fb63197e8e923f01c48eec3e24c25e2
    certainty: static
  - path: bawan-mcp/bawan/backtest/tools.py
    startLine: 393
    endLine: 425
    digest: sha256:2858251561fadf032cf12f009beb9ac45bb1c58fec76b3246a79105630a4e6fa
    certainty: static
edges:
  - type: related_to
    to: bawan.backtest.screener-bridge
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P1 roadmap Task 4 impl-note（edges 回 requirement）
  - at: 2026-12-24
    by: agent
    action: edit
    note: 修正 tools.py citation 範圍 393-426→393-425（函式實際結束行；docstring 微調後重算 digest），P1
      roadmap Task 5 收尾
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 使用者 review ok（m02133）：實作位置 citation verified。
---

