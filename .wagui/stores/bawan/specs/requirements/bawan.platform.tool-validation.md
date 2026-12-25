---
id: bawan.platform.tool-validation
type: requirement
ears: unwanted
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Re-word argument validation errors in Chinese
sources:
  - path: bawan-mcp/bawan/platform/validation.py
    startLine: 91
    endLine: 98
    digest: sha256:53e433e5824bb05321b41f13ad07654001f3179081de01592636da486cdf67e6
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

IF a tool call fails argument validation and the underlying cause is a pydantic ValidationError, THEN THE VALIDATION MIDDLEWARE SHALL raise a ToolError joining every error's Chinese description with "；"; any other exception — including a ValidationError whose cause is not pydantic — propagates unchanged.

Derives from twsemcp.toolkit.validation.on-call-tool