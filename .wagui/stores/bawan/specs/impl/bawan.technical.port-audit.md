---
id: bawan.technical.port-audit
type: impl-note
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 1
title: P2d technical port — implementation & audit record
sources:
  - path: bawan/2026-12-12-bawan-p2-ledger.md
    startLine: 102
    endLine: 111
    digest: sha256:490e47129383f97349ba6d426a4edef21a1a7068cf3545969a06a00d426b7f34
    certainty: static
edges: []
review:
  - at: 2026-12-14
    by: agent
    action: create
    note: Record P2d port outcome + wagui audit (user-requested 收錄, 2026-12-14)
  - at: 2026-12-14
    by: agent
    action: transition
    note: Audit evidence collected 2026-12-14; citations verified
  - at: 2026-12-14
    by: agent
    action: transition
    note: User-requested 收錄 of P2d outcome + wagui audit (2026-12-14); citations
      verified 1/1.
---

P2d (technical / 技術分析) port complete in bawan-mcp; this node records the outcome and the store audit of 2026-12-14.

Implementation (see bawan/2026-12-12-bawan-p2-ledger.md §"Task log — Phase P2d"):
- Task A commit 7684c02: bawan/technical/{types,config,indicators,frame_indicators}.py + tests; 62 tests pass.
- Task B commit a337509: analysis.py, service.py, price_adapter.py (PriceHistorySource Protocol + PriceHistoryAdapter) + tests; full gate 1304 passed; import-layers contract "Technical layers are forward-only" KEPT.
- Task C commit bc85211: price_tools.py (verbatim TWSEMCPServer port, 2 tools), ta_tools.py (verbatim maverick port, R2 rename, 4 tools), bawan/technical/__init__.py chips-pattern wiring, registry.py R10 ruling SOURCE_TAGS bawan.technical {twse}→{twse,tpex}; fidelity diffs = only contract §1 adaptations; server tool count 104→**110**; full gate **1325 passed**; lint-imports 1 kept / 0 broken.
- Stack ruling R1: pandas>=2.3 (resolved pandas 3.1.2 / numpy 2.5.5); R7: tool modules take TYPE_CHECKING ToolRegistrar instead of runtime FastMCP.

Store audit (2026-12-14, wagui on .wagui/stores/bawan):
- reverse_report: 223 specs, all status=confirmed, 0 unknown ids; citation pass rate 223/223 = 100%.
- Full verify_citations: every cited source digest matches current reference files (no drift).
- Function coverage over technical-domain reference facts (7 files: TWSEMCPServer/utils/indicators.py, TWSEMCPServer/tools/analytics/price_tools.py, maverick-mcp/maverick/technical/{analysis,config,indicators,service,tools}.py): **51/64 = 79.7%** cited by confirmed specs. All 13 uncovered facts are private helpers: price_tools._fmt; analysis._round2/_last/_prev/_trend_direction; service._prepare_frame/_require/_levels/__init__/settings/_run/_prepared_frame; tools._require_service. All public functions, tools, indicators, and config accessors are covered.
- check_drift: no changed/moved/missing drift on cited sources.

Covered by the seven confirmed nodes bawan.technical.{analysis,config,indicators,indicators-ext,price-tools,service,tool-surface}.