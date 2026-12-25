---
id: bawan.research.providers.finmind.fetch-news
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch one code's news from FinMind v4
sources:
  - path: bawan-mcp/bawan/research/providers/finmind.py
    startLine: 152
    endLine: 193
    digest: sha256:b247e92cf9a33b8f8e357d02a2fffc97034a906602f52edd29ec7dbdc46915f2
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

WHEN fetching one stock code's news, THE FINMIND PROVIDER SHALL issue a single GET to the FinMind v4 API with Bearer-token auth through the resilient path (breaker finmind_search) and RETURN today's data list, empty if absent; IF the response is HTTP 400 or above, non-JSON, a non-object, or reports a status other than 200, THEN it SHALL raise WebSearchError carrying only status/msg/stock_id, never the token.