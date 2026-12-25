---
id: bawan.research.subagents
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Research Subagents
sources:
  - path: bawan-mcp/bawan/research/agents/subagents.py
    startLine: 228
    endLine: 252
    digest: sha256:5463925248b7989952eceda22dd5657d0648000f27ae75cd0615f3aae193e4a7
    certainty: static
  - path: bawan-mcp/bawan/research/agents/subagents.py
    startLine: 104
    endLine: 122
    digest: sha256:87f5aab42d15a61ba560bf90509e3f185bae31de86a0cf58ec11d086f16954e0
    certainty: static
  - path: bawan-mcp/bawan/research/agents/subagents.py
    startLine: 189
    endLine: 225
    digest: sha256:39ea2bd95a877f1a0fd638cf714414b53aec08af9e6398d2e6201342074d75f1
    certainty: static
  - path: bawan-mcp/bawan/research/agents/subagents.py
    startLine: 409
    endLine: 424
    digest: sha256:3fd92ce0d9a0da82da9effda7f2d4d53322f4707486c08a3542aef625711296e
    certainty: static
  - path: bawan-mcp/bawan/research/agents/subagents.py
    startLine: 355
    endLine: 370
    digest: sha256:1e1d013b252ef9ab5242fdb7dc238f3b8601c3a7106712bde5c6f8f675c02348
    certainty: static
  - path: bawan-mcp/bawan/research/agents/subagents.py
    startLine: 391
    endLine: 406
    digest: sha256:651652847f3e5c7ac8e32f26c1a84c06d75548ce289e71cca543da445ef8fd94
    certainty: static
  - path: bawan-mcp/bawan/research/agents/subagents.py
    startLine: 255
    endLine: 300
    digest: sha256:ba6c7934d323d913a3a17fd33fa316dc9f3ddf1475d66e16beacd62482c274e1
    certainty: static
  - path: bawan-mcp/bawan/research/agents/subagents.py
    startLine: 373
    endLine: 388
    digest: sha256:6a4c9ba6ca50ac5de5806b53818b6090f8485295d843b69a0268e5f744d420f6
    certainty: static
  - path: bawan-mcp/bawan/research/agents/subagents.py
    startLine: 174
    endLine: 186
    digest: sha256:1d341afbcc872a4dfbd2edb8abbbef84e3ef2e482d5645618829e6fc148538f8
    certainty: static
  - path: bawan-mcp/bawan/research/agents/subagents.py
    startLine: 125
    endLine: 154
    digest: sha256:f2cf11da8faee725865ce5fc72fe5106a9e3dd431e32c81ebd6da4c826dfd54c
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

WHEN analyzing specialized results, THE SUBAGENT LAYER SHALL run the ContentAnalyzer over each result that has content, attach the analysis and its credibility score, and skip results without content or whose analysis raises (logged as a warning); WHEN aggregating analyzed results, THE SUBAGENT LAYER SHALL count bullish versus bearish sentiment votes and return the majority direction with the given confidence; IF there are no sentiments or the votes tie, THEN return neutral with confidence 0.5; WHEN a specialized search runs, THE SUBAGENT LAYER SHALL split max_results evenly across queries and any timeout budget across all query/client pairs, run every pair concurrently, skip failed tasks with a warning, dedupe results by URL, and return at most max_results; WHEN competitive research is requested, THE SUBAGENT LAYER SHALL run the specialized pipeline with the competitive spec: market-share/industry queries, up to 8 results, majority-vote sentiment at 0.6 confidence; WHEN fundamental research is requested, THE SUBAGENT LAYER SHALL run the specialized pipeline with the fundamental spec: earnings/valuation/financial-health queries, up to 8 results, majority-vote sentiment at 0.7 confidence; WHEN sentiment research is requested, THE SUBAGENT LAYER SHALL run the specialized pipeline with the sentiment spec: analyst/news/social queries, up to 10 results, and confidence-weighted sentiment aggregation; WHEN a specialized subagent runs, THE SUBAGENT LAYER SHALL generate spec queries, search across all clients, analyze the results, and return research_type, deduped insights (capped at 8), risk factors (6), opportunities (6), aggregated sentiment from the spec's sentiment function, average credibility, sources, and focus areas; WHEN technical research is requested, THE SUBAGENT LAYER SHALL run the specialized pipeline with the technical spec: chart-pattern/indicator queries, up to 6 results, majority-vote sentiment at 0.6 confidence. Like legacy, it is directly callable but not selected by the graph's routing table; IF a search client raises during specialized search, THEN THE SUBAGENT LAYER SHALL log a warning and return no results for that query/client pair so the fan-out continues; WHEN aggregating analyzed results for the sentiment subagent, THE SUBAGENT LAYER SHALL compute a confidence-weighted average score (bullish positive, bearish negative, neutral zero) and return bullish above +0.3, bearish below -0.3, and neutral otherwise, with the average confidence; IF there are no sentiments, THEN return neutral with confidence 0.5.

Derives from maverick.research.agents.subagents.analyze-specialized-results, maverick.research.agents.subagents.majority-sentiment, maverick.research.agents.subagents.perform-specialized-search, maverick.research.agents.subagents.run-competitive-research, maverick.research.agents.subagents.run-fundamental-research, maverick.research.agents.subagents.run-sentiment-research, maverick.research.agents.subagents.run-specialized-research, maverick.research.agents.subagents.run-technical-research, maverick.research.agents.subagents.safe-search, maverick.research.agents.subagents.weighted-sentiment