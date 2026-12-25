---
id: bawan.prompts.workflow-prompts
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: Workflow Prompts
sources:
  - path: bawan-mcp/bawan/platform/prompts.py
    startLine: 1
    endLine: 135
    digest: sha256:4c1d43d5d51502515a9ac718237f2b9b3a5b4543284a763333112426ecc6f33b
    certainty: static
  - path: bawan-mcp/bawan/platform/prompts.py
    startLine: 1
    endLine: 135
    digest: sha256:4c1d43d5d51502515a9ac718237f2b9b3a5b4543284a763333112426ecc6f33b
    certainty: static
  - path: bawan-mcp/bawan/platform/prompts.py
    startLine: 1
    endLine: 135
    digest: sha256:4c1d43d5d51502515a9ac718237f2b9b3a5b4543284a763333112426ecc6f33b
    certainty: static
  - path: bawan-mcp/bawan/platform/prompts.py
    startLine: 1
    endLine: 135
    digest: sha256:4c1d43d5d51502515a9ac718237f2b9b3a5b4543284a763333112426ecc6f33b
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

WHEN an analyst requests the single-ticker analysis workflow, THE PROMPT GENERATOR SHALL return a markdown workflow covering data retrieval, indicator computation, support and resistance identification, and an outlook, optionally embedding the caller-supplied notes into the prompt text; WHEN the server is being assembled, THE PROMPT REGISTRY SHALL register the analysis and portfolio-review workflow prompts on the server and add the backtest workflow prompt only when the backtest-prompt flag is enabled; WHEN a portfolio review is requested, THE PROMPT GENERATOR SHALL return a markdown workflow covering per-holding analysis, allocation and risk checks, and rebalancing suggestions, optionally incorporating the caller-supplied notes into the prompt text; WHEN a backtest workflow is requested, THE PROMPT GENERATOR SHALL return a markdown workflow covering strategy selection, data range, run configuration, and performance review, optionally incorporating the caller-supplied strategy, symbol, and date-range hints into the prompt text.

Derives from maverick.server.prompts.analyze-stock, maverick.server.prompts.register, maverick.server.prompts.review-portfolio, maverick.server.prompts.run-backtest-workflow