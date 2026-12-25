---
id: bawan.research.service-support
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Research Service Support
sources:
  - path: bawan-mcp/bawan/research/service_support.py
    startLine: 247
    endLine: 279
    digest: sha256:7a38c864c926aec933ea198e8f3a0633abe06bd37d96cebc60f4d5a7918e68ee
    certainty: static
  - path: bawan-mcp/bawan/research/service_support.py
    startLine: 129
    endLine: 175
    digest: sha256:2ddbecdfba02fc48a74162e77f743a2d1eb2b5797a9e00f0549d58fb4dd1179b
    certainty: static
  - path: bawan-mcp/bawan/research/service_support.py
    startLine: 203
    endLine: 230
    digest: sha256:2c81276fd5b975dd0963c1fddaf822855bb37118d26239cbc46060af45cec8a3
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

WHEN a research report completes, THE RESEARCH SERVICE SHALL build ResearchMetadata recording persona, scope, timeframe, source counts, sequential_graph execution mode, and elapsed time, flagging timeout_warning when elapsed time reaches 80% of the depth budget, with optimization_features empty and parallel processing disabled to reflect the real architecture rather than legacy's claimed feature list; WHEN research configuration is checked, THE RESEARCH SERVICE SUPPORT SHALL return a (message, details) problem for the first missing prerequisite — the selected search backend (SEARXNG_BASE_URL for searxng, EXA_API_KEY otherwise) first, then the BYOK LLM (LLM_PROVIDER plus LLM_API_KEY and LLM_MODEL) — or None when both are configured; WHEN a research run exceeds its timeout, THE RESEARCH SERVICE SHALL produce a typed ResearchError with error_type "timeout" naming the elapsed budget and scope, carrying reduce_scope and narrow_query suggestions — deliberately dropping legacy's reduce_sources advice, since max_sources no longer affects execution time.

Derives from maverick.research.service-support.build-metadata, maverick.research.service-support.configuration-problem, maverick.research.service-support.timeout-error