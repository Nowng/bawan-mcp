# Module maverick-mcp/maverick/research/agents

<a id="bawan.research.analyzer"></a>
### bawan.research.analyzer — Research Analyzer

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.analyzer.md
- citations:
- maverick-mcp/maverick/research/agents/analyzer.py:206-266 (static) sha256:035a856f8cb8c2d302c14934539ba010e62e818a2d2a83ae080abcc8f7cc5735
- maverick-mcp/maverick/research/agents/analyzer.py:89-157 (static) sha256:d9bc9b2df238bc0cc09b9dd0de409384fa7eb6a6503f72112827d887672d01ca
- maverick-mcp/maverick/research/agents/analyzer.py:159-204 (static) sha256:09c3b59dbccb6c8d93399db5baa827fcb5f634ce23c26c70058890d607d56bff
- maverick-mcp/maverick/research/agents/analyzer.py:48-59 (static) sha256:d4507d8ed7c636071508c98fa7dc95f8f4b6ada7d13d21e3d3c50f154ef17d07

WHEN given a list of (content, source identifier) items, THE CONTENT ANALYZER SHALL analyze them concurrently in batches of 4 via asyncio.gather, preserving input order and enriching each result with its source identifier and a batch_processed flag; IF an individual analysis fails, THEN substitute the fallback analysis for that item, and IF a whole batch raises, THEN every item in the batch gets a fallback with the batch error recorded; WHEN given content and an investor persona, THE CONTENT ANALYZER SHALL prompt the LLM with the persona's focus keywords, risk focus, and time horizon, and return insights, sentiment direction and confidence, risk factors, opportunities, normalized credibility and relevance scores, and a summary; IF the LLM call or JSON parsing fails, THEN log a warning and return the keyword-based fallback analysis instead; IF AI analysis is unavailable or fails, THEN THE CONTENT ANALYZER SHALL score sentiment by counting positive versus negative keyword hits in the content, derive relevance from persona keyword matches, and return a result marked fallback_used with neutral 0.5 credibility; WHEN an analysis score arrives as a number, numeric string, or a provider score object, THE CONTENT ANALYZER SHALL accept it as a float bounded to [0, 1]; IF the value is missing its 'score' key, is a bool or non-numeric, non-finite, or out of range, THEN raise ValueError so bad scores never reach synthesis arithmetic.

Derives from maverick.research.agents.analyzer.analyze-content-batch, maverick.research.agents.analyzer.analyze-content, maverick.research.agents.analyzer.fallback-analysis, maverick.research.agents.analyzer.normalized-score

<a id="bawan.research.graph"></a>
### bawan.research.graph — Research Graph

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.graph.md
- citations:
- maverick-mcp/maverick/research/agents/graph.py:374-391 (static) sha256:5bda6f104487a241e12f7f9d1e914c8a0980e437dd284e74cda139e1a3c2590f
- maverick-mcp/maverick/research/agents/graph.py:300-310 (static) sha256:ae50e4472e763a8ca1edb6af5e17e31179cf9135b10b19b4f1da8fdd64a7eeaa
- maverick-mcp/maverick/research/agents/graph.py:155-189 (static) sha256:95f63615fac61912f4b97b278748239a58b28852607d80fb4975f838873dd568
- maverick-mcp/maverick/research/agents/graph.py:337-372 (static) sha256:ccf1028d34f50c262016562118b38ae65158071fe18841745db39c7b2167b7d2
- maverick-mcp/maverick/research/agents/graph.py:488-498 (static) sha256:7967c9f6a0c87950dda3ee48afe56ff076aea56b03a99b50371a3967818e11c6
- maverick-mcp/maverick/research/agents/graph.py:316-324 (static) sha256:70cd7feb11729e2f0c4f9eab333fe14d9361acb442ac783929521d5320a6faab
- maverick-mcp/maverick/research/agents/graph.py:282-298 (static) sha256:83612357532fc0243c33ee7f0fb6a3315d3fa75c09e4bc694a18e468d4c7c4f0
- maverick-mcp/maverick/research/agents/graph.py:195-262 (static) sha256:b140a884d6e9d89cc161ef5af2a420ad0e5e0740c266051dc8f6d234fc039f46
- maverick-mcp/maverick/research/agents/graph.py:264-280 (static) sha256:68dac88dc9664f0a9e98b509ec37676864db76177637d2d5e7c4d2c5356af74c
- maverick-mcp/maverick/research/agents/graph.py:393-403 (static) sha256:a92c4656cd4b01333a6c5287abb76ba1e9043ef446578aaf3342c70b83fb4d1e
- maverick-mcp/maverick/research/agents/graph.py:405-419 (static) sha256:59f4bb5523de8bf6d10c5d22dc4d93a14ce72bf686f71329588a87b8bc4e2aff
- maverick-mcp/maverick/research/agents/graph.py:326-335 (static) sha256:7f8eca1875a1eeba939f5e2bd186a9da5de28f7294b8793a6750c973f7833d76
- maverick-mcp/maverick/research/agents/graph.py:455-486 (static) sha256:09ff597febc8601be753274222e2679e966c8853c241169302742bc19013f13f
- maverick-mcp/maverick/research/agents/graph.py:430-453 (static) sha256:72ae14ba8c12089bb4c9978cd295eef215f128a9bfdc740b06d1ead63529603b

WHEN the analyze_content node runs, THE RESEARCH GRAPH SHALL batch-analyze the content of every search result through the ContentAnalyzer, pair each analysis back with its source, set the status to validating, and return a Command with no goto so routing is decided exclusively by the conditional edge; WHEN market sentiment analysis is requested, THE DEEP RESEARCH AGENT SHALL prefix the topic with 'market sentiment analysis: ', restrict focus areas to sentiment, market_mood, and investor_sentiment, and run the comprehensive workflow with a default 7-day timeframe; THE DEEP RESEARCH GRAPH SHALL wire plan_research, execute_searches, analyze_content, validate_sources, synthesize_findings, and generate_citations, with a conditional edge from analyze_content to the sentiment, fundamental, competitive, or validation branch; all other transitions use each node's own Command(goto=...), and the graph compiles without a checkpointer so it runs statelessly per invocation; WHEN the execute_searches node runs, THE RESEARCH GRAPH SHALL run every (query, client) pair concurrently via asyncio.gather up to the depth's max_searches, log and skip failed tasks, dedupe results by URL, and cap the unique results at the depth's max_sources before moving to analyze_content; WHEN the generate_citations node runs, THE RESEARCH GRAPH SHALL build numbered SourceCitation entries for all validated sources with their credibility scores, set the status to completed, and end the graph; WHEN the plan_research node runs, THE RESEARCH GRAPH SHALL generate search queries for the topic and persona via the synthesis layer, capped at the depth configuration's max_searches, set the status to searching, and move to execute_searches; WHEN comprehensive company research is requested for a symbol, THE DEEP RESEARCH AGENT SHALL build the topic '<symbol> company financial analysis and outlook', add competitive and market focus areas when competitive analysis is requested, and run the comprehensive workflow; WHEN called with a topic, session id, depth, focus areas, and timeframe, THE DEEP RESEARCH AGENT SHALL run the full sequential graph and return a typed ResearchReport with findings, citations, and execution time; IF no search clients are configured, THEN raise ResearchAgentError, IF validation yields no usable sources, THEN raise InsufficientEvidenceError, and map any other graph failure to ResearchAgentError; WHEN general topic research is requested, THE DEEP RESEARCH AGENT SHALL run the comprehensive workflow for the query, delegating to research_comprehensive with the given focus areas, timeframe, and depth; WHEN focus areas are checked after content analysis, THE RESEARCH GRAPH SHALL select the sentiment branch for sentiment/news/social areas, the fundamental branch for fundamental/financial/earnings areas, the competitive branch for competitive/market/industry areas, and the validation branch otherwise; WHEN a specialized branch is selected, THE RESEARCH GRAPH SHALL invoke the branch's runner with the content analyzer, search clients, persona, and topic, store the result in specialized_findings, set the status to validating, and move to validate_sources; IF a search client raises for a query, THEN THE RESEARCH GRAPH SHALL log a warning naming the client type and return no results for that pair, so one failing provider never aborts the whole search fan-out; WHEN the synthesize_findings node runs, THE RESEARCH GRAPH SHALL build a synthesis prompt from the topic, persona, validated sources, and credibility scores, ask the LLM for the narrative, assemble typed findings from the synthesis text, merge in specialized findings when present, and move to generate_citations; WHEN the validate_sources node runs, THE RESEARCH GRAPH SHALL score each analyzed source's credibility, keep only sources meeting the credibility threshold, and record credibility and source-diversity scores; IF no source passes, THEN raise InsufficientEvidenceError so the run fails loudly instead of synthesizing from nothing.

Derives from maverick.research.agents.graph.analyze-content, maverick.research.agents.graph.analyze-market-sentiment, maverick.research.agents.graph.build-graph, maverick.research.agents.graph.execute-searches, maverick.research.agents.graph.generate-citations, maverick.research.agents.graph.plan-research, maverick.research.agents.graph.research-company-comprehensive, maverick.research.agents.graph.research-comprehensive, maverick.research.agents.graph.research-topic, maverick.research.agents.graph.route-specialized-analysis, maverick.research.agents.graph.run-specialized, maverick.research.agents.graph.safe-search, maverick.research.agents.graph.synthesize-findings, maverick.research.agents.graph.validate-sources

<a id="bawan.research.subagents"></a>
### bawan.research.subagents — Research Subagents

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.subagents.md
- citations:
- maverick-mcp/maverick/research/agents/subagents.py:226-250 (static) sha256:5463925248b7989952eceda22dd5657d0648000f27ae75cd0615f3aae193e4a7
- maverick-mcp/maverick/research/agents/subagents.py:102-120 (static) sha256:87f5aab42d15a61ba560bf90509e3f185bae31de86a0cf58ec11d086f16954e0
- maverick-mcp/maverick/research/agents/subagents.py:187-223 (static) sha256:39ea2bd95a877f1a0fd638cf714414b53aec08af9e6398d2e6201342074d75f1
- maverick-mcp/maverick/research/agents/subagents.py:407-422 (static) sha256:3fd92ce0d9a0da82da9effda7f2d4d53322f4707486c08a3542aef625711296e
- maverick-mcp/maverick/research/agents/subagents.py:353-368 (static) sha256:1e1d013b252ef9ab5242fdb7dc238f3b8601c3a7106712bde5c6f8f675c02348
- maverick-mcp/maverick/research/agents/subagents.py:389-404 (static) sha256:651652847f3e5c7ac8e32f26c1a84c06d75548ce289e71cca543da445ef8fd94
- maverick-mcp/maverick/research/agents/subagents.py:253-298 (static) sha256:ba6c7934d323d913a3a17fd33fa316dc9f3ddf1475d66e16beacd62482c274e1
- maverick-mcp/maverick/research/agents/subagents.py:371-386 (static) sha256:6a4c9ba6ca50ac5de5806b53818b6090f8485295d843b69a0268e5f744d420f6
- maverick-mcp/maverick/research/agents/subagents.py:172-184 (static) sha256:1d341afbcc872a4dfbd2edb8abbbef84e3ef2e482d5645618829e6fc148538f8
- maverick-mcp/maverick/research/agents/subagents.py:123-152 (static) sha256:f2cf11da8faee725865ce5fc72fe5106a9e3dd431e32c81ebd6da4c826dfd54c

WHEN analyzing specialized results, THE SUBAGENT LAYER SHALL run the ContentAnalyzer over each result that has content, attach the analysis and its credibility score, and skip results without content or whose analysis raises (logged as a warning); WHEN aggregating analyzed results, THE SUBAGENT LAYER SHALL count bullish versus bearish sentiment votes and return the majority direction with the given confidence; IF there are no sentiments or the votes tie, THEN return neutral with confidence 0.5; WHEN a specialized search runs, THE SUBAGENT LAYER SHALL split max_results evenly across queries and any timeout budget across all query/client pairs, run every pair concurrently, skip failed tasks with a warning, dedupe results by URL, and return at most max_results; WHEN competitive research is requested, THE SUBAGENT LAYER SHALL run the specialized pipeline with the competitive spec: market-share/industry queries, up to 8 results, majority-vote sentiment at 0.6 confidence; WHEN fundamental research is requested, THE SUBAGENT LAYER SHALL run the specialized pipeline with the fundamental spec: earnings/valuation/financial-health queries, up to 8 results, majority-vote sentiment at 0.7 confidence; WHEN sentiment research is requested, THE SUBAGENT LAYER SHALL run the specialized pipeline with the sentiment spec: analyst/news/social queries, up to 10 results, and confidence-weighted sentiment aggregation; WHEN a specialized subagent runs, THE SUBAGENT LAYER SHALL generate spec queries, search across all clients, analyze the results, and return research_type, deduped insights (capped at 8), risk factors (6), opportunities (6), aggregated sentiment from the spec's sentiment function, average credibility, sources, and focus areas; WHEN technical research is requested, THE SUBAGENT LAYER SHALL run the specialized pipeline with the technical spec: chart-pattern/indicator queries, up to 6 results, majority-vote sentiment at 0.6 confidence. Like legacy, it is directly callable but not selected by the graph's routing table; IF a search client raises during specialized search, THEN THE SUBAGENT LAYER SHALL log a warning and return no results for that query/client pair so the fan-out continues; WHEN aggregating analyzed results for the sentiment subagent, THE SUBAGENT LAYER SHALL compute a confidence-weighted average score (bullish positive, bearish negative, neutral zero) and return bullish above +0.3, bearish below -0.3, and neutral otherwise, with the average confidence; IF there are no sentiments, THEN return neutral with confidence 0.5.

Derives from maverick.research.agents.subagents.analyze-specialized-results, maverick.research.agents.subagents.majority-sentiment, maverick.research.agents.subagents.perform-specialized-search, maverick.research.agents.subagents.run-competitive-research, maverick.research.agents.subagents.run-fundamental-research, maverick.research.agents.subagents.run-sentiment-research, maverick.research.agents.subagents.run-specialized-research, maverick.research.agents.subagents.run-technical-research, maverick.research.agents.subagents.safe-search, maverick.research.agents.subagents.weighted-sentiment

<a id="bawan.research.synthesis"></a>
### bawan.research.synthesis — Research Synthesis

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.research.synthesis.md
- citations:
- maverick-mcp/maverick/research/agents/synthesis.py:313-332 (static) sha256:65d271e2a76b4d2f5f2534f368045ba801492f139103a54cc0a71c297dc07412
- maverick-mcp/maverick/research/agents/synthesis.py:139-171 (static) sha256:b985b70107cdbe3a78602f204bcfee477585378dd6b0f6a072385ab98ecbca82
- maverick-mcp/maverick/research/agents/synthesis.py:182-223 (static) sha256:2c6c2c92d455fb0406c38fd7a61679f8b8a91ba06dfd40fe70d8825034c2b572
- maverick-mcp/maverick/research/agents/synthesis.py:271-290 (static) sha256:d8b35e23ca65e6b0fc2b2cfa987275041f90c04dd12d240a9421f56d549a0c2b
- maverick-mcp/maverick/research/agents/synthesis.py:94-124 (static) sha256:14254ee25514157087cf4726ad0ac9f5f027849ca273641e700783e0661bee81
- maverick-mcp/maverick/research/agents/synthesis.py:131-136 (static) sha256:6a6270969869f429c822dbd85b82a51d242ef373ed58e326724f9657469d9a71
- maverick-mcp/maverick/research/agents/synthesis.py:247-268 (static) sha256:a542ff0dc17f4359442f0680fa8d1198d30e23de02299aa0dfbe1f83f19d334a
- maverick-mcp/maverick/research/agents/synthesis.py:365-391 (static) sha256:b4acb90f978cbfe7ffce68ef16cd146ffcb1aa6f7160fe2c2bbfb2a3b36afaea
- maverick-mcp/maverick/research/agents/synthesis.py:293-310 (static) sha256:7bcf50303169b47b129f32839f3f27cf32887ebf8167f2df9de69b34b34c1efa
- maverick-mcp/maverick/research/agents/synthesis.py:74-91 (static) sha256:9194e7d56e80c353a6ac2f12ab887b5bf8b5d808be70b89405247410094b7cce
- maverick-mcp/maverick/research/agents/synthesis.py:335-362 (static) sha256:1d382ffe05270085caf7129ccd80e37edd11d32ed62dd7d8b493f74bdd920f3f
- maverick-mcp/maverick/research/agents/synthesis.py:234-244 (static) sha256:50bfab12e27208481b3459e8b063e9bc8ccfb82c3b653172e4a367bfd8cf7a6c

WHEN assembling findings, THE SYNTHESIS LAYER SHALL compute overall sentiment once from the validated sources and build a ResearchFindings with the synthesis text, key insights, sentiment, risk assessment, investment implications, and confidence score; WHEN building the synthesis prompt, THE SYNTHESIS LAYER SHALL enumerate the validated sources with titles, top insights, sentiment, and credibility, and ask the LLM for an executive summary, key findings, investment implications, risks, recommended actions, and confidence reasoning tailored to the persona; WHEN computing overall sentiment, THE SYNTHESIS LAYER SHALL weight each source's sentiment (+1 bullish, -1 bearish, 0 neutral) by confidence times credibility, classify the weighted average as bullish above 0.2, bearish below -0.2, neutral otherwise, and return direction, confidence, consensus, and source count; IF there are no sources, THEN return neutral with confidence and consensus 0.5; WHEN computing confidence, THE SYNTHESIS LAYER SHALL average four factors - source count (capped at 10), average credibility, average relevance, and domain diversity (capped at 5 distinct domains) - and round to 2 decimals; IF there are no sources, THEN return 0.0; WHEN scoring a source, THE SYNTHESIS LAYER SHALL start from 0.5, add domain bonuses (.gov/.edu/.org or recognized financial sites), add recency bonuses for sources published within 30 or 90 days, blend in the analysis credibility score when present, and clamp the result to 1.0; WHEN source diversity is computed, THE SYNTHESIS LAYER SHALL return the fraction of validated sources drawn from distinct URL domains, or 0.0 when there are no sources. This is a port addition: legacy always left the sequential path's diversity score at 0.0; WHEN deriving implications, THE SYNTHESIS LAYER SHALL pool deduped opportunities (capped at 5) and threats (capped at 5) from all sources, attach the recommended action from the already-computed overall sentiment and persona, and set the time horizon from the persona's research focus; WHEN the workflow completes, THE SYNTHESIS LAYER SHALL assemble a typed ResearchReport with success status, deep_research agent type, persona, topic, depth, findings, source count, confidence, citations, execution time, queries used, and source diversity; WHEN building citations, THE SYNTHESIS LAYER SHALL create a numbered SourceCitation per validated source with title, URL, publication date, author, credibility score, and relevance score; WHEN search queries are generated, THE SYNTHESIS LAYER SHALL combine three base queries (financial analysis, investment research, market outlook) with the persona's top keywords and sources, and cap the list at max_searches; WHEN a specialized subagent contributed findings, THE SYNTHESIS LAYER SHALL fold its insights, risks, and opportunities into the general findings by union, dedup, and cap (10 insights, 8 risks, 5 opportunities), deliberately leaving overall_sentiment and confidence_score untouched; WHEN recommending an action, THE SYNTHESIS LAYER SHALL return gradual position building for conservative personas or position initiation for others when sentiment is bullish above 0.7 confidence, caution/wait when bearish above 0.7 confidence, and 'monitor closely - mixed signals suggest waiting for clarity' otherwise.

Derives from maverick.research.agents.synthesis.build-research-findings, maverick.research.agents.synthesis.build-synthesis-prompt, maverick.research.agents.synthesis.calculate-overall-sentiment, maverick.research.agents.synthesis.calculate-research-confidence, maverick.research.agents.synthesis.calculate-source-credibility, maverick.research.agents.synthesis.calculate-source-diversity, maverick.research.agents.synthesis.derive-investment-implications, maverick.research.agents.synthesis.format-research-report, maverick.research.agents.synthesis.generate-citations, maverick.research.agents.synthesis.generate-search-queries, maverick.research.agents.synthesis.merge-specialized-findings, maverick.research.agents.synthesis.recommend-action
