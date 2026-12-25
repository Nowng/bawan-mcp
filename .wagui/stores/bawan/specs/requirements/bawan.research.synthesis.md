---
id: bawan.research.synthesis
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Research Synthesis
sources:
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 315
    endLine: 334
    digest: sha256:65d271e2a76b4d2f5f2534f368045ba801492f139103a54cc0a71c297dc07412
    certainty: static
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 141
    endLine: 173
    digest: sha256:b985b70107cdbe3a78602f204bcfee477585378dd6b0f6a072385ab98ecbca82
    certainty: static
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 184
    endLine: 225
    digest: sha256:2c6c2c92d455fb0406c38fd7a61679f8b8a91ba06dfd40fe70d8825034c2b572
    certainty: static
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 273
    endLine: 292
    digest: sha256:d8b35e23ca65e6b0fc2b2cfa987275041f90c04dd12d240a9421f56d549a0c2b
    certainty: static
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 96
    endLine: 126
    digest: sha256:14254ee25514157087cf4726ad0ac9f5f027849ca273641e700783e0661bee81
    certainty: static
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 133
    endLine: 138
    digest: sha256:6a6270969869f429c822dbd85b82a51d242ef373ed58e326724f9657469d9a71
    certainty: static
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 249
    endLine: 270
    digest: sha256:a542ff0dc17f4359442f0680fa8d1198d30e23de02299aa0dfbe1f83f19d334a
    certainty: static
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 367
    endLine: 393
    digest: sha256:b4acb90f978cbfe7ffce68ef16cd146ffcb1aa6f7160fe2c2bbfb2a3b36afaea
    certainty: static
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 295
    endLine: 312
    digest: sha256:7bcf50303169b47b129f32839f3f27cf32887ebf8167f2df9de69b34b34c1efa
    certainty: static
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 76
    endLine: 93
    digest: sha256:9194e7d56e80c353a6ac2f12ab887b5bf8b5d808be70b89405247410094b7cce
    certainty: static
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 337
    endLine: 364
    digest: sha256:1d382ffe05270085caf7129ccd80e37edd11d32ed62dd7d8b493f74bdd920f3f
    certainty: static
  - path: bawan-mcp/bawan/research/agents/synthesis.py
    startLine: 236
    endLine: 246
    digest: sha256:50bfab12e27208481b3459e8b063e9bc8ccfb82c3b653172e4a367bfd8cf7a6c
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

WHEN assembling findings, THE SYNTHESIS LAYER SHALL compute overall sentiment once from the validated sources and build a ResearchFindings with the synthesis text, key insights, sentiment, risk assessment, investment implications, and confidence score; WHEN building the synthesis prompt, THE SYNTHESIS LAYER SHALL enumerate the validated sources with titles, top insights, sentiment, and credibility, and ask the LLM for an executive summary, key findings, investment implications, risks, recommended actions, and confidence reasoning tailored to the persona; WHEN computing overall sentiment, THE SYNTHESIS LAYER SHALL weight each source's sentiment (+1 bullish, -1 bearish, 0 neutral) by confidence times credibility, classify the weighted average as bullish above 0.2, bearish below -0.2, neutral otherwise, and return direction, confidence, consensus, and source count; IF there are no sources, THEN return neutral with confidence and consensus 0.5; WHEN computing confidence, THE SYNTHESIS LAYER SHALL average four factors - source count (capped at 10), average credibility, average relevance, and domain diversity (capped at 5 distinct domains) - and round to 2 decimals; IF there are no sources, THEN return 0.0; WHEN scoring a source, THE SYNTHESIS LAYER SHALL start from 0.5, add domain bonuses (.gov/.edu/.org or recognized financial sites), add recency bonuses for sources published within 30 or 90 days, blend in the analysis credibility score when present, and clamp the result to 1.0; WHEN source diversity is computed, THE SYNTHESIS LAYER SHALL return the fraction of validated sources drawn from distinct URL domains, or 0.0 when there are no sources. This is a port addition: legacy always left the sequential path's diversity score at 0.0; WHEN deriving implications, THE SYNTHESIS LAYER SHALL pool deduped opportunities (capped at 5) and threats (capped at 5) from all sources, attach the recommended action from the already-computed overall sentiment and persona, and set the time horizon from the persona's research focus; WHEN the workflow completes, THE SYNTHESIS LAYER SHALL assemble a typed ResearchReport with success status, deep_research agent type, persona, topic, depth, findings, source count, confidence, citations, execution time, queries used, and source diversity; WHEN building citations, THE SYNTHESIS LAYER SHALL create a numbered SourceCitation per validated source with title, URL, publication date, author, credibility score, and relevance score; WHEN search queries are generated, THE SYNTHESIS LAYER SHALL combine three base queries (financial analysis, investment research, market outlook) with the persona's top keywords and sources, and cap the list at max_searches; WHEN a specialized subagent contributed findings, THE SYNTHESIS LAYER SHALL fold its insights, risks, and opportunities into the general findings by union, dedup, and cap (10 insights, 8 risks, 5 opportunities), deliberately leaving overall_sentiment and confidence_score untouched; WHEN recommending an action, THE SYNTHESIS LAYER SHALL return gradual position building for conservative personas or position initiation for others when sentiment is bullish above 0.7 confidence, caution/wait when bearish above 0.7 confidence, and 'monitor closely - mixed signals suggest waiting for clarity' otherwise.

Derives from maverick.research.agents.synthesis.build-research-findings, maverick.research.agents.synthesis.build-synthesis-prompt, maverick.research.agents.synthesis.calculate-overall-sentiment, maverick.research.agents.synthesis.calculate-research-confidence, maverick.research.agents.synthesis.calculate-source-credibility, maverick.research.agents.synthesis.calculate-source-diversity, maverick.research.agents.synthesis.derive-investment-implications, maverick.research.agents.synthesis.format-research-report, maverick.research.agents.synthesis.generate-citations, maverick.research.agents.synthesis.generate-search-queries, maverick.research.agents.synthesis.merge-specialized-findings, maverick.research.agents.synthesis.recommend-action