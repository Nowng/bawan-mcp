---
id: bawan.research.service
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Research Service
sources:
  - path: bawan-mcp/bawan/research/service.py
    startLine: 309
    endLine: 383
    digest: sha256:9e707a21b820e81d04bd90fad5ac7ae8e656ae947e9b7a8f493a2668a0099dd9
    certainty: static
  - path: bawan-mcp/bawan/research/service.py
    startLine: 385
    endLine: 451
    digest: sha256:c75ffbc7dc9fd8165297cf45218c3ed3e532e7ea5215a39ac6be9173ee1aeea2
    certainty: static
  - path: bawan-mcp/bawan/research/service.py
    startLine: 203
    endLine: 224
    digest: sha256:06312031268e3fd1857b3ce8985eefad9d226ea574b88a4573725a795820c780
    certainty: static
  - path: bawan-mcp/bawan/research/service.py
    startLine: 231
    endLine: 307
    digest: sha256:77b15ecd7805407e95eba9cca1d1e7a6601d858b05cc04fa437a627cb607cc9c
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
    note: 裁決（2026-12-15，user）：service.py 硬依賴具體 providers（:110-112 import
      base/exa/searxng），台股專屬裁決下不能 verbatim port。排入 P4e：保留架構（配置驗證／agent_factory
      seam／asyncio.wait_for 執行），provider 接线改為台股專屬（FinMind/TWSE/Anue，待新建）。在此之前
      blocked；research tools 的 configure() 接线一併於 P4e 落地。
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "P4e wiring update (2026-12-15 revision): service.py adapted port in P4e
      injects the amended provider set — SearXNG (kept) + FinMind (new) + Anue
      (new) — not TW-only replacements. Any provider unavailable (missing
      SEARXNG_BASE_URL / FINMIND_API_TOKEN) → graceful degradation via
      missing_sources, no crash. Design: bawan/2026-12-15-bawan-p4e-design.md
      v2."
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "BLOCKED lifted — P4e-E1/E2 landed 2026-12-15: service.py adapted port
      injects the amended provider set (Anue always; FinMind when
      FINMIND_API_TOKEN set; SearXNG when SEARXNG_BASE_URL set;
      Sequence[SearchClient], graceful degradation via missing_sources) —
      commits ec81b63, fd989d4, 0e27c5b, 685b495 (E1) + 69fcd6e, f6beb80,
      c660505, 80e75f7 (E2). exa-py dropped from [research] extra; research
      tools probe langgraph-only; register_tools configure(ResearchService())
      block added; test_init guards released. Final P4e gate: 2745 passed / 0
      failed, lint-imports 11 kept / 0 broken. DeepResearchAgent architecture
      retained per design v2."
---

WHEN a company research request arrives for a symbol, THE RESEARCH SERVICE SHALL validate configuration, resolve persona and the company-specific depth/timeframe/max-sources settings, run the agent's research_company_comprehensive under the depth timeout with optional competitive analysis, and RETURN a CompanyResearchResult with the real report fields and symbol/competitive-analysis metadata; IF configuration is missing, the run times out, or the agent fails, THEN it SHALL RETURN the corresponding typed ResearchError rather than raise; WHEN a sentiment analysis request arrives for a topic, THE RESEARCH SERVICE SHALL validate configuration, resolve persona and the sentiment depth/timeframe/max-sources settings, run the agent's analyze_market_sentiment under the depth timeout, and RETURN a SentimentAnalysisResult with overall sentiment, top-3 insights, and opportunity-based themes; IF configuration is missing, the run times out, or the agent fails, THEN it SHALL RETURN the corresponding typed ResearchError rather than raise; WHEN a research request begins, THE RESEARCH SERVICE SHALL check the selected search backend and the LLM provider configuration and RETURN a typed ResearchError naming exactly what to set (search key or base URL, then LLM_PROVIDER/LLM_API_KEY/LLM_MODEL) or None when configured; IF LLM provider settings construction raises a pydantic ValueError (LLM_PROVIDER set without key/model/base URL), THEN the error is routed through the same typed configuration-error shape instead of escaping raw; WHEN a comprehensive research request arrives with a query, THE RESEARCH SERVICE SHALL validate configuration, resolve persona, depth, sources, and timeframe from arguments and settings, run the agent's research_topic under asyncio.wait_for with the depth timeout, and RETURN a ComprehensiveResearchResult built from the real ResearchReport fields (synthesis summary, top-5 insights, opportunity-based themes, computed timeout warning); IF configuration is missing, the run times out, or the agent fails, THEN it SHALL RETURN the corresponding typed ResearchError rather than raise.

Derives from maverick.research.service.analyze-company, maverick.research.service.analyze-sentiment, maverick.research.service.configuration-error, maverick.research.service.run-comprehensive