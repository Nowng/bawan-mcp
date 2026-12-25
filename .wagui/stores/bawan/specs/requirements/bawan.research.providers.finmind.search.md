---
id: bawan.research.providers.finmind.search
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Search FinMind news for stock codes
sources:
  - path: bawan-mcp/bawan/research/providers/finmind.py
    startLine: 93
    endLine: 150
    digest: sha256:a6422f1717b8a7337372d071ae6741c1bf62ea3451a246617a1b39125b7477c0
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
---

WHEN a research query arrives, THE FINMIND PROVIDER SHALL scan it for up to five unique 4–6-digit TW stock codes, fetch each code's news for today through the resilient HTTP path, and RETURN results sorted by (financial_relevance, score), truncated to num_results. IF no codes are found it SHALL return an empty list, IF the provider is disabled it SHALL raise WebSearchError, and IF every per-code fetch fails it SHALL raise WebSearchError while still returning any partial successes.