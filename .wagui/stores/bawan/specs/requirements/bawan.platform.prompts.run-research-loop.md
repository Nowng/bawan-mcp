---
id: bawan.platform.prompts.run-research-loop
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.9
title: Render quant research loop prompt
sources:
  - path: bawan-mcp/bawan/platform/prompts.py
    startLine: 92
    endLine: 125
    digest: sha256:c3a103ae1410a451f78bb78ba257fedbd500777c5497ccc50fb6ca57db16d002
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

WHEN the research-loop prompt is requested, THE PROMPT REGISTRY SHALL return a structured quant research loop workflow for the uppercased ticker, appending the supplied hypothesis as a research focus when present, walking the agent through experiment creation, strategy listing, baseline and optimized backtests, signal export with IC/quantile/turnover measurement, report generation, and findings recording with a final verdict.