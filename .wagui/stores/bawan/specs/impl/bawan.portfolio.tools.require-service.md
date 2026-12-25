---
id: bawan.portfolio.tools.require-service
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Return configured service or raise RuntimeError
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 75
    endLine: 78
    digest: sha256:66f484e98980d3592e412b8d688be9f794b83ada817ec70773d55a5bd540f703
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

Returns the configured PortfolioService, raising RuntimeError when configure(service) has not been called.