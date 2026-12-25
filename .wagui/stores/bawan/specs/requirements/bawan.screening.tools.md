---
id: bawan.screening.tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Screening Tools
sources:
  - path: bawan-mcp/bawan/screening/tools.py
    startLine: 96
    endLine: 105
    digest: sha256:21c6faf9872e9de919989ffb2a9d33299c1d268ce8623bafa1e9749c80eb9da3
    certainty: static
  - path: bawan-mcp/bawan/screening/tools.py
    startLine: 72
    endLine: 81
    digest: sha256:c031109cfaa9c80b655740e92949c26bfc84bc5d5043249b541a925079b992f4
    certainty: static
  - path: bawan-mcp/bawan/screening/tools.py
    startLine: 60
    endLine: 69
    digest: sha256:18b266db11874b7347ce53cc2d0bc6007526de7b348daaffe7f3380906c33bec
    certainty: static
  - path: bawan-mcp/bawan/screening/tools.py
    startLine: 108
    endLine: 127
    digest: sha256:fc627480905769d39e2a742a31835f07bf82df499eba9330680cd8d76caef4af
    certainty: static
  - path: bawan-mcp/bawan/screening/tools.py
    startLine: 84
    endLine: 93
    digest: sha256:45b8871a477e259159a4f030a0b8476957a4c4b8ff64f6fb0ab1ead9b74726cb
    certainty: static
  - path: bawan-mcp/bawan/screening/tools.py
    startLine: 159
    endLine: 184
    digest: sha256:18b35d83334dee821177d819d403326cb22c6a8148186a7fa6b0613a10580154
    certainty: static
  - path: bawan-mcp/bawan/screening/tools.py
    startLine: 130
    endLine: 156
    digest: sha256:969e7ddf0c17f118718db6ab20228e3babba72801b61353b9cee596156497a13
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

WHEN screening_get_all is called, THE SCREENING TOOL SHALL delegate to service.get_all, dump the model, add "status": "success", and return it — the latest snapshot of each screen, each independently dated; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_bearish is called, THE SCREENING TOOL SHALL delegate to service.get_bearish with limit (default 20) and optional min_score, returning the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_bullish is called, THE SCREENING TOOL SHALL delegate to service.get_bullish with limit (default 20) and optional min_score, returning the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_by_criteria is called, THE SCREENING TOOL SHALL build a ScreeningCriteria from the optional min_momentum_score, min_volume, max_price, and min_combined_score arguments (AND-ed), delegate to service.get_by_criteria with limit (default 20), and return the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_supply_demand is called, THE SCREENING TOOL SHALL delegate to service.get_supply_demand with limit (default 20) and optional min_momentum_score, returning the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN register is called, THE SCREENING TOOL LAYER SHALL register the five read-only getters with read_only_hint annotations and screening_run_screens with read_only_hint False, destructive_hint False, idempotent_hint True; WHEN screening_run_screens is called, THE SCREENING TOOL SHALL recompute the named screen (validity checked at runtime by service.run_screen's ValueError) or all three when screen is omitted, always returning a screen-name -> ScreenRun mapping so callers never branch on shape. WHEN every run screened zero symbols, THE SCREENING TOOL SHALL return the error payload explaining the local universe is empty and pointing to the price-history fetch tools. Other exceptions become {"status": "error", "error": str(exc)}.

Derives from maverick.screening.tools.get-all, maverick.screening.tools.get-bearish, maverick.screening.tools.get-bullish, maverick.screening.tools.get-by-criteria, maverick.screening.tools.get-supply-demand, maverick.screening.tools.register, maverick.screening.tools.run-screens