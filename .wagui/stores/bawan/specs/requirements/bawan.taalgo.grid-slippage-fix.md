---
id: bawan.taalgo.grid-slippage-fix
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.95
title: TA/algo — Phase 0：optimize_parameters grid 補傳 slippage
sources:
  - path: bawan/2026-12-18-bawan-ta-algo-roadmap-plan.md
    startLine: 1
    endLine: 106
    digest: sha256:f3926a051424ed43a71f3a17cb0ee2e3bafce28956d9784a72a6903c6926611e
    certainty: static
  - path: bawan-mcp/bawan/backtest/engine.py
    startLine: 454
    endLine: 574
    digest: sha256:1c4122483de5fdce10d07cb3c99cb81e510a5bf7612f0098491af598ecbc6459
    certainty: static
edges: []
review:
  - at: 2026-12-18
    by: agent
    action: create
    note: Roadmap Phase 0；裁示 m15351＋m15401（六案全核准）。
  - at: 2026-12-18
    by: agent
    action: transition
    note: 六裁決已拍板（m15401），送審。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m15494）：9 節點全數確認，開始 Phase 0。
  - at: 2026-12-18
    by: agent
    action: note
    note: Phase 0 實作完成（2026-12-18）：engine.py grid loop 補
      slippage=settings.slippage（commit 23dde64）；legacy 補丁測試翻轉為等價測試＋best-result
      重釘（best_metric -0.6723566663671698、total_return
      -0.16583454876777579、max_drawdown -0.28666462415604754）。Gates：模組 21
      passed；全量 3036 passed/221 deselected/1 xfailed；lint-imports 11 kept/0
      broken；ruff 無新增問題（S112/format 為基線既有）。Ledger 已補記於
      bawan/2026-12-15-bawan-p4-ledger.md。
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Citation re-pointed to post-fix code: old range 303-400 was recorded
      against the PRE-fix engine.py (digest c5323973… matches 23dde64^ exactly —
      verified). Fix commit 23dde64 shifted lines; new range 371-491 = current
      optimize_parameters (grid loop now passes slippage=settings.slippage at
      :439, docstring :396-400 cites this spec). Roadmap plan source
      unchanged/verified."
  - at: 2026-12-18
    by: agent
    action: create
    note: Roadmap Phase 0；裁示 m15351＋m15401（六案全核准）。
  - at: 2026-12-18
    by: agent
    action: transition
    note: 六裁決已拍板（m15401），送審。
  - at: 2026-12-18
    by: user
    action: transition
    note: 使用者裁示確認（m15494）：9 節點全數確認，開始 Phase 0。
  - at: 2026-12-18
    by: agent
    action: note
    note: Phase 0 實作完成（2026-12-18）：engine.py grid loop 補
      slippage=settings.slippage（commit 23dde64）；legacy 補丁測試翻轉為等價測試＋best-result
      重釘（best_metric -0.6723566663671698、total_return
      -0.16583454876777579、max_drawdown -0.28666462415604754）。Gates：模組 21
      passed；全量 3036 passed/221 deselected/1 xfailed；lint-imports 11 kept/0
      broken；ruff 無新增問題（S112/format 為基線既有）。Ledger 已補記於
      bawan/2026-12-15-bawan-p4-ledger.md。
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Citation re-pointed to post-fix code: old range 303-400 was recorded
      against the PRE-fix engine.py (digest c5323973… matches 23dde64^ exactly —
      verified). Fix commit 23dde64 shifted lines; new range 371-491 = current
      optimize_parameters (grid loop now passes slippage=settings.slippage at
      :439, docstring :396-400 cites this spec). Roadmap plan source
      unchanged/verified."
  - at: 2026-12-18
    by: agent
    action: edit
    note: "Citation re-pointed again: §2A commit b63a49a inserted
      run_combined_backtest (+83 lines), shifting optimize_parameters from
      371-491 to 454-574 (file end). Content digest UNCHANGED (1c412248…
      identical — function body untouched since 23dde64), confirming pure line
      shift. Docstring cite now at :479-483."
---

