---
id: bawan.research.provider-searxng
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: SearXNG Search Provider
sources:
  - path: bawan-mcp/bawan/research/providers/searxng.py
    startLine: 158
    endLine: 209
    digest: sha256:49cee3236744b33299a89aa0036812a7d8cfd594e00c6cb228bca02d56007886
    certainty: static
  - path: bawan-mcp/bawan/research/providers/searxng.py
    startLine: 105
    endLine: 156
    digest: sha256:18535492fe9adbcf32d1842d730d76d2ff860cceed6206a85e9b53af5e12baf7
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
    note: P4 前置 tension（2026-12-15，orchestrator）：同 provider-exa —
      FEATURE-MAP.md:124「provider 換成台股專屬」vs 本節點 body 的 maverick SearXNG verbatim
      行為。待用戶裁決 (a) verbatim port 或 (b) 台股專屬改寫；裁決前暂缓实作。
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: 裁決（2026-12-15，user）：同 provider-exa — 台股專屬方案確認，verbatim SearXNG port 取消，凍結至
      P4e。
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "REVIVED (2026-12-15, user ruling revision): SearXNG 保留不要移除——SearXNG
      也能搜尋新聞。Status changes from CANCELLED to verbatim port in P4e (source
      maverick-mcp/maverick/research/providers/searxng.py:103-154, 156-207;
      verbatim rule applies per confirmed node). SEARXNG_BASE_URL env config
      already exists in bawan/research/config.py:105-112. See
      bawan-mcp/bawan/p4-porting-contract.md §0 AMENDMENT + FEATURE-MAP H1 (修訂
      2026-12-15) + bawan/2026-12-15-bawan-p4e-design.md v2."
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "Revival landed: P4e-B ported bawan/research/providers/searxng.py verbatim
      (R3, commits 76216e8/6af906a); P4e-E1 wired it as default-always-on
      provider via service injection when SEARXNG_BASE_URL set (commit ec81b63).
      The earlier tension (node said Exa-only era) is resolved by design v2
      (2026-12-15): SearXNG kept, Exa cancelled."
---

WHEN a SearXNG response arrives, THE SEARXNG PROVIDER SHALL convert its JSON results into the shared provider result shape (snippets capped at 2000 chars, financial-relevance and authority scoring, default score 0.7), sorted by relevance then score; IF the instance answers 403 or non-JSON body, THEN it SHALL raise WebSearchError with instructions to enable the JSON format in settings.yml, and IF the status is any other 4xx/5xx, THEN raise WebSearchError with the HTTP status; WHEN a search is requested, THE SEARXNG PROVIDER SHALL refuse with WebSearchError while unhealthy, otherwise issue a resilient GET to /search through the shared rate limiter and circuit breaker under an adaptive timeout, record success or failure for the health gate, and RETURN at most num_results normalized results; timeouts, breaker-open, and HTTP errors are wrapped as WebSearchError.

Derives from maverick.research.providers.searxng.normalize-response, maverick.research.providers.searxng.search