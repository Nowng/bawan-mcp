---
id: bawan.platform.server-assembly
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Assemble all domain services onto one FastMCP server
sources:
  - path: bawan-mcp/bawan/platform/server.py
    startLine: 1
    endLine: 67
    digest: sha256:00383571c18136edb5ff69dadbee96e14a6969cb6aac0859000ff264b7848c86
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

WHEN the application boots, THE BAWAN MCP SERVER SHALL build a single FastMCP instance by resolving the shared platform settings, engine, and cache, then constructing MarketDataService first and injecting it into the screening, portfolio, and technical services, wiring JournalService into the portfolio tools, and configuring and registering every domain's tools and prompts; Backtesting and Research services are constructed and registered only when their optional extras are installed, so a base install never raises during assembly.

Derives from maverick.server.assembly.build-server