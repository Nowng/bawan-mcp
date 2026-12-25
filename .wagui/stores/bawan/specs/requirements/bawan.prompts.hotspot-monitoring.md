---
id: bawan.prompts.hotspot-monitoring
type: requirement
ears: event
status: confirmed
nature: presentation
origin: explicit
confidence: 0.85
title: Market hotspot monitoring prompt template
sources:
  - path: bawan-mcp/bawan/prompts/market_hotspot_monitoring_prompt.py
    startLine: 6
    endLine: 113
    digest: sha256:f2f52282e9779817bdedfeb97209b7ed140760fd88a8dc2c7c32409af9df0022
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

WHEN a user requests market hotspot monitoring, THE PROMPT TEMPLATE SHALL return Chinese guidance for scope news, trading, or comprehensive, directing the agent to detect hotspots from announcements, trading-activity indicators, and macro data, using only actual tool returns.

Derives from twsemcp.prompts.market-hotspot-monitoring-prompt.market-hotspot-monitoring