---
id: bawan.research.providers.finmind.fin-mind-provider
type: requirement
ears: ubiquitous
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Serve FinMind news as additive source
sources:
  - path: bawan-mcp/bawan/research/providers/finmind.py
    startLine: 59
    endLine: 238
    digest: sha256:f07b73d040eaee9e6139e334ce40fb6fbb5c87f373e6bc5f8ea6dfb15354e902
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

THE FINMIND PROVIDER SHALL serve as an additive TW-news research source backed by the FinMind v4 API, degrading individually — a missing token or repeated failures disable only this provider, never the others — and normalizing every result to the shared 11-key provider shape so research agents cannot tell the backends apart.