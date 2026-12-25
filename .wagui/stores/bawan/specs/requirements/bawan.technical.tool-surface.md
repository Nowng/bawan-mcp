---
id: bawan.technical.tool-surface
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: Technical Tool Surface
sources:
  - path: bawan-mcp/bawan/technical/ta_tools.py
    startLine: 19
    endLine: 27
    digest: sha256:a7dc1803eb685f33d3f4e3d7384a9f222007b902c12186426a680cfdd90c4ecd
    certainty: static
  - path: bawan-mcp/bawan/technical/ta_tools.py
    startLine: 19
    endLine: 27
    digest: sha256:a7dc1803eb685f33d3f4e3d7384a9f222007b902c12186426a680cfdd90c4ecd
    certainty: static
  - path: bawan-mcp/bawan/technical/ta_tools.py
    startLine: 19
    endLine: 27
    digest: sha256:a7dc1803eb685f33d3f4e3d7384a9f222007b902c12186426a680cfdd90c4ecd
    certainty: static
  - path: bawan-mcp/bawan/technical/ta_tools.py
    startLine: 19
    endLine: 27
    digest: sha256:a7dc1803eb685f33d3f4e3d7384a9f222007b902c12186426a680cfdd90c4ecd
    certainty: static
  - path: bawan-mcp/bawan/technical/ta_tools.py
    startLine: 19
    endLine: 27
    digest: sha256:a7dc1803eb685f33d3f4e3d7384a9f222007b902c12186426a680cfdd90c4ecd
    certainty: static
  - path: bawan-mcp/bawan/technical/ta_tools.py
    startLine: 19
    endLine: 27
    digest: sha256:a7dc1803eb685f33d3f4e3d7384a9f222007b902c12186426a680cfdd90c4ecd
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

WHEN the server assembly supplies a TechnicalService, THE TECHNICAL TOOLS MODULE SHALL store it in the module-level seam that every tool function calls through, keeping the tool functions themselves free of any service-construction concerns; WHEN the technical_get_full_technical_analysis tool is called, THE TECHNICAL SERVICE SHALL run get_full_analysis for the requested calendar days (levels default to 30 trailing bars; indicators fetch additional warm-up history) and return the full dumped analysis with status success; on any exception IT SHALL return an error status dict; WHEN the technical_get_macd_analysis tool is called, THE TECHNICAL SERVICE SHALL run get_macd with optional fast, slow, and signal period overrides (None falling back to TechnicalSettings defaults) and return the dumped analysis with an upper-cased ticker and status success; on any exception IT SHALL return an error status dict carrying the exception message; WHEN register is called with a FastMCP instance, THE TECHNICAL TOOLS MODULE SHALL register all four technical tools under their own function names, each carrying the honest read-only annotation; WHEN the technical_get_rsi_analysis tool is called, THE TECHNICAL SERVICE SHALL run the configured service's get_rsi with optional period and days overrides and return the dumped analysis with an upper-cased ticker and status success; on any exception IT SHALL return an error status dict carrying the exception message instead of raising; WHEN the technical_get_support_resistance tool is called, THE TECHNICAL SERVICE SHALL run get_support_resistance for the requested calendar days (None uses the sr_lookback default of 30 bars) and return the observed low/high range with method and bar count — without synthetic price levels — plus an upper-cased ticker and status success; on any exception IT SHALL return an error status dict.

Derives from maverick.technical.tools.configure, maverick.technical.tools.full-technical-analysis, maverick.technical.tools.macd-analysis, maverick.technical.tools.register, maverick.technical.tools.rsi-analysis, maverick.technical.tools.support-resistance