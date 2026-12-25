---
id: bawan.research.providers-base
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Research Providers Base
sources:
  - path: bawan-mcp/bawan/research/providers/base.py
    startLine: 73
    endLine: 98
    digest: sha256:5d965569ad86edb9d9ba3e91028e41bb51a9bde7a0ea329a23be67db7fdef59e
    certainty: static
  - path: bawan-mcp/bawan/research/providers/base.py
    startLine: 147
    endLine: 149
    digest: sha256:902d479d64e99cf54239a43419a6fc6be9129d7c8b1909850267ba7a44622e59
    certainty: static
  - path: bawan-mcp/bawan/research/providers/base.py
    startLine: 100
    endLine: 125
    digest: sha256:f7862c0b832ee6c446f65f7b6ab60052ac87f21ccc0b7212ffabc6dcdd6b4f9d
    certainty: static
  - path: bawan-mcp/bawan/research/providers/base.py
    startLine: 127
    endLine: 135
    digest: sha256:361fdc059c708a7dd2f11e3a0956698b7c82103fe1b446275b7a4130c8fe4027
    certainty: static
  - path: bawan-mcp/bawan/research/providers/base.py
    startLine: 151
    endLine: 176
    digest: sha256:56746ee5806e6d160a366c97f1f7e9fe723ba7e4bf172d8826d9eebe9f8d2fe7
    certainty: static
  - path: bawan-mcp/bawan/research/providers/base.py
    startLine: 141
    endLine: 145
    digest: sha256:1ba7b1d6ecca1a3c38a7cfe28addc9c5eca4c686ef6ce6859421e5beeab1633b
    certainty: static
  - path: bawan-mcp/bawan/research/providers/base.py
    startLine: 178
    endLine: 194
    digest: sha256:62cea8b3a6b84d14d9814a959d305b7f089d6f469eced40f0e76d5afae135323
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
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: 裁決関連（2026-12-15）：base.py 為 provider-agnostic 架構（WebSearchProvider
      ABC＋WebSearchError＋timeout tiers＋health gate），依 FEATURE-MAP「maverick agent
      架構保留」於 P4e（TW provider 子階段）verbatim port；P4b/P4c 不提前。
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "P4e wiring update (2026-12-15 revision): base.py verbatim port proceeds
      in P4e as planned, but the provider set it wires is now SearXNG (kept,
      verbatim) + FinMind (new, token via FINMIND_API_TOKEN env only, never
      hard-coded) + Anue (new, public JSON). Exa stays cancelled. Design:
      bawan/2026-12-15-bawan-p4e-design.md v2."
---

WHEN a search timeout is calculated, THE SEARCH PROVIDER SHALL tier it by query length (30s for up to 3 words, 45s up to 8 words, 60s beyond) and, when a positive timeout budget is given, shrink it to 60% of the budget with a 30-second floor, never returning less than the 30-second minimum; THE WEB SEARCH PROVIDER SHALL expose an async get_content(url) returning extracted content for a URL; the base implementation raises NotImplementedError for subclasses to override; WHEN a search failure is recorded, THE SEARCH PROVIDER SHALL increment the failure count and disable the provider (with a warning) after the configured timeout-failure threshold consecutive timeouts or 6 non-timeout failures; WHEN a search succeeds, THE SEARCH PROVIDER SHALL log a recovery message if there were prior failures, then reset the failure count to zero and mark the provider healthy again; WHEN searching multiple providers, THE SEARCH PROVIDER SHALL run each query through self.search per provider (defaulting to ['exa']), log and skip failed queries, and return results aggregated per provider name; THE WEB SEARCH PROVIDER SHALL expose an async search(query, num_results=10, timeout_budget=None) returning a list of result dicts; the base implementation raises NotImplementedError for subclasses to override; WHEN a timeframe string is converted, THE SEARCH PROVIDER SHALL map '1d', '1w', and '1m' to the corresponding date before now formatted as YYYY-MM-DD, and return None for unsupported timeframes.

Derives from maverick.research.providers.base.calculate-timeout, maverick.research.providers.base.get-content, maverick.research.providers.base.record-failure, maverick.research.providers.base.record-success, maverick.research.providers.base.search-multiple-providers, maverick.research.providers.base.search, maverick.research.providers.base.timeframe-to-date