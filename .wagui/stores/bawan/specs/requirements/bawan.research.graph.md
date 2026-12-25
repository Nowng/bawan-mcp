---
id: bawan.research.graph
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Research Graph
sources:
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 376
    endLine: 393
    digest: sha256:5bda6f104487a241e12f7f9d1e914c8a0980e437dd284e74cda139e1a3c2590f
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 302
    endLine: 312
    digest: sha256:ae50e4472e763a8ca1edb6af5e17e31179cf9135b10b19b4f1da8fdd64a7eeaa
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 157
    endLine: 191
    digest: sha256:95f63615fac61912f4b97b278748239a58b28852607d80fb4975f838873dd568
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 339
    endLine: 374
    digest: sha256:ccf1028d34f50c262016562118b38ae65158071fe18841745db39c7b2167b7d2
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 490
    endLine: 500
    digest: sha256:7967c9f6a0c87950dda3ee48afe56ff076aea56b03a99b50371a3967818e11c6
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 318
    endLine: 326
    digest: sha256:70cd7feb11729e2f0c4f9eab333fe14d9361acb442ac783929521d5320a6faab
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 284
    endLine: 300
    digest: sha256:83612357532fc0243c33ee7f0fb6a3315d3fa75c09e4bc694a18e468d4c7c4f0
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 197
    endLine: 264
    digest: sha256:b140a884d6e9d89cc161ef5af2a420ad0e5e0740c266051dc8f6d234fc039f46
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 266
    endLine: 282
    digest: sha256:68dac88dc9664f0a9e98b509ec37676864db76177637d2d5e7c4d2c5356af74c
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 395
    endLine: 405
    digest: sha256:a92c4656cd4b01333a6c5287abb76ba1e9043ef446578aaf3342c70b83fb4d1e
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 407
    endLine: 421
    digest: sha256:59f4bb5523de8bf6d10c5d22dc4d93a14ce72bf686f71329588a87b8bc4e2aff
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 328
    endLine: 337
    digest: sha256:7f8eca1875a1eeba939f5e2bd186a9da5de28f7294b8793a6750c973f7833d76
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 457
    endLine: 488
    digest: sha256:09ff597febc8601be753274222e2679e966c8853c241169302742bc19013f13f
    certainty: static
  - path: bawan-mcp/bawan/research/agents/graph.py
    startLine: 432
    endLine: 455
    digest: sha256:72ae14ba8c12089bb4c9978cd295eef215f128a9bfdc740b06d1ead63529603b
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

WHEN the analyze_content node runs, THE RESEARCH GRAPH SHALL batch-analyze the content of every search result through the ContentAnalyzer, pair each analysis back with its source, set the status to validating, and return a Command with no goto so routing is decided exclusively by the conditional edge; WHEN market sentiment analysis is requested, THE DEEP RESEARCH AGENT SHALL prefix the topic with 'market sentiment analysis: ', restrict focus areas to sentiment, market_mood, and investor_sentiment, and run the comprehensive workflow with a default 7-day timeframe; THE DEEP RESEARCH GRAPH SHALL wire plan_research, execute_searches, analyze_content, validate_sources, synthesize_findings, and generate_citations, with a conditional edge from analyze_content to the sentiment, fundamental, competitive, or validation branch; all other transitions use each node's own Command(goto=...), and the graph compiles without a checkpointer so it runs statelessly per invocation; WHEN the execute_searches node runs, THE RESEARCH GRAPH SHALL run every (query, client) pair concurrently via asyncio.gather up to the depth's max_searches, log and skip failed tasks, dedupe results by URL, and cap the unique results at the depth's max_sources before moving to analyze_content; WHEN the generate_citations node runs, THE RESEARCH GRAPH SHALL build numbered SourceCitation entries for all validated sources with their credibility scores, set the status to completed, and end the graph; WHEN the plan_research node runs, THE RESEARCH GRAPH SHALL generate search queries for the topic and persona via the synthesis layer, capped at the depth configuration's max_searches, set the status to searching, and move to execute_searches; WHEN comprehensive company research is requested for a symbol, THE DEEP RESEARCH AGENT SHALL build the topic '<symbol> company financial analysis and outlook', add competitive and market focus areas when competitive analysis is requested, and run the comprehensive workflow; WHEN called with a topic, session id, depth, focus areas, and timeframe, THE DEEP RESEARCH AGENT SHALL run the full sequential graph and return a typed ResearchReport with findings, citations, and execution time; IF no search clients are configured, THEN raise ResearchAgentError, IF validation yields no usable sources, THEN raise InsufficientEvidenceError, and map any other graph failure to ResearchAgentError; WHEN general topic research is requested, THE DEEP RESEARCH AGENT SHALL run the comprehensive workflow for the query, delegating to research_comprehensive with the given focus areas, timeframe, and depth; WHEN focus areas are checked after content analysis, THE RESEARCH GRAPH SHALL select the sentiment branch for sentiment/news/social areas, the fundamental branch for fundamental/financial/earnings areas, the competitive branch for competitive/market/industry areas, and the validation branch otherwise; WHEN a specialized branch is selected, THE RESEARCH GRAPH SHALL invoke the branch's runner with the content analyzer, search clients, persona, and topic, store the result in specialized_findings, set the status to validating, and move to validate_sources; IF a search client raises for a query, THEN THE RESEARCH GRAPH SHALL log a warning naming the client type and return no results for that pair, so one failing provider never aborts the whole search fan-out; WHEN the synthesize_findings node runs, THE RESEARCH GRAPH SHALL build a synthesis prompt from the topic, persona, validated sources, and credibility scores, ask the LLM for the narrative, assemble typed findings from the synthesis text, merge in specialized findings when present, and move to generate_citations; WHEN the validate_sources node runs, THE RESEARCH GRAPH SHALL score each analyzed source's credibility, keep only sources meeting the credibility threshold, and record credibility and source-diversity scores; IF no source passes, THEN raise InsufficientEvidenceError so the run fails loudly instead of synthesizing from nothing.

Derives from maverick.research.agents.graph.analyze-content, maverick.research.agents.graph.analyze-market-sentiment, maverick.research.agents.graph.build-graph, maverick.research.agents.graph.execute-searches, maverick.research.agents.graph.generate-citations, maverick.research.agents.graph.plan-research, maverick.research.agents.graph.research-company-comprehensive, maverick.research.agents.graph.research-comprehensive, maverick.research.agents.graph.research-topic, maverick.research.agents.graph.route-specialized-analysis, maverick.research.agents.graph.run-specialized, maverick.research.agents.graph.safe-search, maverick.research.agents.graph.synthesize-findings, maverick.research.agents.graph.validate-sources