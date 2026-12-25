---
id: bawan.taalgo.combined-portfolio-backtest
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.95
title: TA/algo — Phase 2a：合併式組合回測（vectorbt 原生多資產）
sources:
  - path: bawan/2026-12-18-bawan-ta-algo-roadmap-plan.md
    startLine: 1
    endLine: 106
    digest: sha256:f3926a051424ed43a71f3a17cb0ee2e3bafce28956d9784a72a6903c6926611e
    certainty: static
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 363
    endLine: 442
    digest: sha256:507e84d401960edbf611e93bba411072a5634809cbd9e848bf1c764525e66363
    certainty: static
edges: []
review:
  - at: 2026-12-18
    by: agent
    action: create
    note: Roadmap Phase 2a。
  - at: 2026-12-18
    by: agent
    action: transition
    note: 六裁決已拍板（m15401），送審。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m15494）。
  - at: 2026-12-18
    by: agent
    action: create
    note: Roadmap Phase 2a。
  - at: 2026-12-18
    by: agent
    action: transition
    note: 六裁決已拍板（m15401），送審。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m15494）。
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Citation re-pointed to shipped code: old range 303-370 was recorded
      pre-§2A; commit b63a49a inserted run_combined_backtest, shifting lines.
      New range 363-442 = current run_combined_backtest (docstring :378-386
      cites vectorbt cash_sharing golden-probe semantics). Roadmap source
      unchanged/verified."
---

