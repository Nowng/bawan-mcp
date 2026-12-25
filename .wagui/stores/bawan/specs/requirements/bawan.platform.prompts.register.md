---
id: bawan.platform.prompts.register
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register prompts, gating backtesting extras
sources:
  - path: bawan-mcp/bawan/platform/prompts.py
    startLine: 128
    endLine: 135
    digest: sha256:847cc22e47e585cf530005f7ed517e333fee4232fb360b23597dac0957ae06a1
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

WHEN prompts are registered onto the MCP server, THE PROMPT REGISTRY SHALL register analyze_stock and review_portfolio unconditionally and additionally register run_backtest_workflow and run_research_loop only when the backtesting extra is installed.