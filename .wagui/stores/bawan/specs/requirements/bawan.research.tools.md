---
id: bawan.research.tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Research Tools
sources:
  - path: bawan-mcp/bawan/research/tools.py
    startLine: 163
    endLine: 174
    digest: sha256:db037d7a9cdcc3d2b701079fd8431bcdf39bd8d64919fc61c9bc12fd5799d8f8
    certainty: static
  - path: bawan-mcp/bawan/research/tools.py
    startLine: 106
    endLine: 129
    digest: sha256:640fe533bb3541e130511a7e3fd9bf5fd3bebad1d72972c04dc5a53252aba05c
    certainty: static
  - path: bawan-mcp/bawan/research/tools.py
    startLine: 132
    endLine: 153
    digest: sha256:df226fb820789d321016e3db38f08cc1c1e26d4ac52afd8368611f12cecfa831
    certainty: static
  - path: bawan-mcp/bawan/research/tools.py
    startLine: 74
    endLine: 103
    digest: sha256:46103bdeaa9b1dfd5119b88542b8700e1e2b35313324f0a144033e1f1fec4caf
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
---

WHEN register is called, THE RESEARCH TOOLS MODULE SHALL register all three research_* tools with readOnlyHint and openWorldHint annotations, or — when the [research] extra (langgraph/exa-py) is not installed — register zero tools and log one warning telling the user to install the extra; it never raises either way, so a base install boots without a traceback; WHEN the research_analyze_company tool is invoked with a symbol and optional include_competitive_analysis and persona, THE RESEARCH TOOLS SHALL delegate to ResearchService.analyze_company and return the typed result envelope as JSON with status "success"; any failure returns {"status": "error", "error": ...}; WHEN the research_analyze_sentiment tool is invoked with a topic and optional timeframe and persona, THE RESEARCH TOOLS SHALL delegate to ResearchService.analyze_sentiment and return the typed result envelope as JSON with status "success"; any failure returns {"status": "error", "error": ...}; WHEN the research_run_comprehensive tool is invoked with a query and optional persona, research_scope, max_sources, and timeframe, THE RESEARCH TOOLS SHALL delegate to ResearchService.run_comprehensive and return the typed result envelope as JSON with status "success"; any failure — missing service or a raised exception — returns {"status": "error", "error": ...}.

Derives from maverick.research.tools.register, maverick.research.tools.research-analyze-company, maverick.research.tools.research-analyze-sentiment, maverick.research.tools.research-run-comprehensive