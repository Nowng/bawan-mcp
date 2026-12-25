---
id: bawan.prompts.stock-trend-analysis
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: Stock trend analysis prompt template
sources:
  - path: bawan-mcp/bawan/prompts/twse_stock_trend_prompt.py
    startLine: 3
    endLine: 73
    digest: sha256:8cf6c2dab94f64d1ee5a348c88bd705ef7e672b0273acf06ed33b82ad044ca8d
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

WHEN a user requests trend analysis for a stock over a period, THE PROMPT TEMPLATE SHALL return Chinese guidance mapping short-, medium-, and long-term analysis to the corresponding bawan tool sets across technical, fundamental, chip, sentiment, and news dimensions, and forbid conclusions not backed by real tool data.

Derives from twsemcp.prompts.twse-stock-trend-prompt.stock-trend-analysis-prompt