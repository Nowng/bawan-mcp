---
id: bawan.portfolio.tools.configure
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Wire module-level portfolio service instances
sources:
  - path: bawan-mcp/bawan/portfolio/tools.py
    startLine: 57
    endLine: 72
    digest: sha256:6f2c0a61f2bcc6bb78efc9e32ef90e7efd2b5233d626d8ac6a6f3a6b2bab8c8a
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

Stores the given PortfolioService in the module-level seam every tool function calls through, and forwards the optional JournalService to tools_journal.configure.