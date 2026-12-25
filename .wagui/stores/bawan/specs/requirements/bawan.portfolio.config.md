---
id: bawan.portfolio.config
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Return cached portfolio settings singleton
sources:
  - path: bawan-mcp/bawan/portfolio/config.py
    startLine: 69
    endLine: 71
    digest: sha256:5df487d0144a514a7b1c7065451d29bf8646d204ac35f1a4cf91f34811886036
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

THE PORTFOLIO SETTINGS ACCESSOR SHALL return the process-wide cached PortfolioSettings singleton, building it from the environment on first use only.

Derives from maverick.portfolio.config.get-portfolio-settings