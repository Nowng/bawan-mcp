---
id: bawan.backtest.tools-support
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Build the bounded success response payload
sources:
  - path: bawan-mcp/bawan/backtest/tools_support.py
    startLine: 94
    endLine: 99
    digest: sha256:a117f7a9d69fba0d07f57af32bc0eca29e4c12cfc1edc599826453bafb2c860e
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

WHEN a service-backed backtesting tool call succeeds, THE BACKTESTING TOOL LAYER SHALL dump the result to JSON, downsample every nested equity/drawdown series and cap trades with counts, add status "success", and RETURN that payload so MCP responses stay bounded.

Derives from maverick.backtesting.tools-support.success-payload