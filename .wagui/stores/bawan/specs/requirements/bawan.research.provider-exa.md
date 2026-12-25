---
id: bawan.research.provider-exa
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Exa Search Provider
sources:
  - path: bawan-mcp/bawan/p4-porting-contract.md
    startLine: 22
    endLine: 23
    digest: sha256:c43c33df04f09c8d014a69ee9b03d14e0f61ba72fe3c6f45d9d06e626747c4c4
    certainty: static
  - path: bawan-mcp/bawan/p4-porting-contract.md
    startLine: 34
    endLine: 38
    digest: sha256:905c69b687f20e7aa8012ee7c0822e204f208d7c53e6448a4fc64513bd239327
    certainty: static
  - path: bawan-mcp/bawan/p4-porting-contract.md
    startLine: 115
    endLine: 120
    digest: sha256:0e9c4176296dd16f84f16878184ad67f7f53ebd2b56b206ee924a8337fa4825c
    certainty: static
  - path: bawan-mcp/bawan/research/config.py
    startLine: 66
    endLine: 66
    digest: sha256:80514ef2164f38327cd8995a168c4ea04bc04040928c280e44354fbad7dc8942
    certainty: static
  - path: bawan/2026-12-15-bawan-p4e-design.md
    startLine: 49
    endLine: 49
    digest: sha256:88e5538457670cbbc2a983c4c1ffbbd5eeeb8c98b37154c9fc33aa9c8fd056bc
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
    note: P4 前置 tension（2026-12-15，orchestrator）：FEATURE-MAP.md:124 與
      node-inventory.md:344 記載 provider
      依決策#2「換成台股專屬（FinMind+TWSE+Anue/CMoney）」，但本節點 body 描述的是 maverick Exa 行為的
      verbatim port。實作前需用戶裁決：(a) verbatim port maverick Exa provider，或 (b)
      改寫為台股專屬 provider（則本節點需重撰）。在裁決前此節點暂缓实作。
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "裁決（2026-12-15，user）：「台股專屬 vs verbatim」通過 — 確認 FEATURE-MAP 決策 #2
      方向：provider 換成台股專屬（FinMind＋TWSE官方＋Anue/CMoney），maverick agent 架構保留。本節點的
      Exa verbatim port 取消，不實作；exa.py 僅留作 P4e（TW provider 子階段）的參考材料。節點凍結至 P4e
      重撰。"
  - at: 2026-12-15
    by: orchestrator
    action: note
    note: "STAYS CANCELLED (2026-12-15 revision): user's amendment kept SearXNG but
      did NOT rescue Exa — Exa remains cancelled per 決策#2 original ruling. If
      this reading is wrong the user will say so at design approval (p4e-design
      v2 flags the assumption). No porting in P4e."
  - at: 2026-12-23
    by: agent
    action: note
    note: "2026-12-23: maverick-mcp tree deleted per user approval (all impl
      integrated into bawan git tree; Exa was CANCELLED, never ported). The 6
      exa.py source citations are unrecoverable post-deletion; redirected to
      surviving ruling evidence: p4-porting-contract.md:22-23 (CANCELLED),
      :34-38 (stays CANCELLED + amendment note), :115-120 (P4e deferral table
      incl. original exa.py range map), research/config.py:66 (Exa is
      cancelled), 2026-12-15-bawan-p4e-design.md:49 (❌ Exa 維持取消). Body kept as
      historical record of the cancelled maverick Exa behavior."
---

WHEN a query lacks financial context, THE EXA PROVIDER SHALL append financial analysis terms for company-like queries, stock performance terms for short uppercase tickers, and SEC filings terms for analysis/research queries; otherwise it returns the query unchanged; WHEN building Exa parameters, THE EXA PROVIDER SHALL set the query, result count, and 5000-char text contents, then apply per-strategy options: authoritative includes financial domains with a 2020 cutoff, comprehensive excludes social domains with neural type and a 2018 cutoff, hybrid excludes social domains with a 2019 cutoff, and auto excludes the first five social domains; the financial query enhancer is applied when it changes the query; WHEN an Exa response arrives, THE EXA PROVIDER SHALL convert each result to the standard dict shape - content truncated to 2000 chars and raw content to 5000, score defaulting to 0.7, financial relevance, domain, and authoritativeness - and sort by financial relevance then score; WHEN a financial search is requested, THE EXA PROVIDER SHALL delegate to the shared strategy runner with the requested strategy ('hybrid', 'authoritative', 'comprehensive', or 'auto'), defaulting to hybrid; WHEN a search strategy runs, THE EXA PROVIDER SHALL refuse with WebSearchError when unhealthy, compute the adaptive timeout, and execute the call (lazily importing exa_py and normalizing the response) under the platform circuit breaker named 'exa_search' with asyncio.wait_for; IF it times out, the circuit is open, or the call fails, THEN record the failure and raise WebSearchError, while success records a reset; WHEN a general web search is requested, THE EXA PROVIDER SHALL delegate to the shared strategy runner with the 'auto' strategy, honoring the adaptive timeout and optional timeout budget.

Derives from maverick.research.providers.exa.enhance-financial-query, maverick.research.providers.exa.get-search-params, maverick.research.providers.exa.normalize-response, maverick.research.providers.exa.search-financial, maverick.research.providers.exa.search-with-strategy, maverick.research.providers.exa.search