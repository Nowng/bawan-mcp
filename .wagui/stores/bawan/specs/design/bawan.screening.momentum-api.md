---
id: bawan.screening.momentum-api
type: design-decision
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Momentum-screening API contract (bw_screen_momentum_*)
sources:
  - path: bawan/2026-12-12-bawan-spec-design.md
    startLine: 83
    endLine: 84
    digest: sha256:c6aaaf37fbf634b112ef462290a37d35dc6c4bba1bc55972e0c043d587c3f70e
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

THE BAUAN SCREENING LAYER SHALL expose the rubric-based momentum screen as its own LLM-facing API surface named bw_screen_momentum_*, separate from the value screen, with the maverick rubric adapted to bawan's TW data source and stock universe, so the two screening strategies stay parallel and independently callable.