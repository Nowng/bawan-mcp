---
id: bawan.research.analyzer
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Research Analyzer
sources:
  - path: bawan-mcp/bawan/research/agents/analyzer.py
    startLine: 208
    endLine: 268
    digest: sha256:035a856f8cb8c2d302c14934539ba010e62e818a2d2a83ae080abcc8f7cc5735
    certainty: static
  - path: bawan-mcp/bawan/research/agents/analyzer.py
    startLine: 91
    endLine: 159
    digest: sha256:d9bc9b2df238bc0cc09b9dd0de409384fa7eb6a6503f72112827d887672d01ca
    certainty: static
  - path: bawan-mcp/bawan/research/agents/analyzer.py
    startLine: 161
    endLine: 206
    digest: sha256:09c3b59dbccb6c8d93399db5baa827fcb5f634ce23c26c70058890d607d56bff
    certainty: static
  - path: bawan-mcp/bawan/research/agents/analyzer.py
    startLine: 50
    endLine: 61
    digest: sha256:d4507d8ed7c636071508c98fa7dc95f8f4b6ada7d13d21e3d3c50f154ef17d07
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

WHEN given a list of (content, source identifier) items, THE CONTENT ANALYZER SHALL analyze them concurrently in batches of 4 via asyncio.gather, preserving input order and enriching each result with its source identifier and a batch_processed flag; IF an individual analysis fails, THEN substitute the fallback analysis for that item, and IF a whole batch raises, THEN every item in the batch gets a fallback with the batch error recorded; WHEN given content and an investor persona, THE CONTENT ANALYZER SHALL prompt the LLM with the persona's focus keywords, risk focus, and time horizon, and return insights, sentiment direction and confidence, risk factors, opportunities, normalized credibility and relevance scores, and a summary; IF the LLM call or JSON parsing fails, THEN log a warning and return the keyword-based fallback analysis instead; IF AI analysis is unavailable or fails, THEN THE CONTENT ANALYZER SHALL score sentiment by counting positive versus negative keyword hits in the content, derive relevance from persona keyword matches, and return a result marked fallback_used with neutral 0.5 credibility; WHEN an analysis score arrives as a number, numeric string, or a provider score object, THE CONTENT ANALYZER SHALL accept it as a float bounded to [0, 1]; IF the value is missing its 'score' key, is a bool or non-numeric, non-finite, or out of range, THEN raise ValueError so bad scores never reach synthesis arithmetic.

Derives from maverick.research.agents.analyzer.analyze-content-batch, maverick.research.agents.analyzer.analyze-content, maverick.research.agents.analyzer.fallback-analysis, maverick.research.agents.analyzer.normalized-score