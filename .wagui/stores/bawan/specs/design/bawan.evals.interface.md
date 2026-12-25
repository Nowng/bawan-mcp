---
id: bawan.evals.interface
type: design-decision
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Agent-eval interface (bawan-bundled)
sources:
  - path: bawan/2026-12-12-bawan-spec-design.md
    startLine: 131
    endLine: 136
    digest: sha256:291a103374928343637533e5d59c26f42ced4af3c11e2dcd068e67f2bef31d96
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

THE BAUAN PLATFORM SHALL define its agent-eval interface in-project and bundle it with bawan rather than depend on an external eval service, retaining the maverick evals architecture (cases, judge, traces) behind an interface this project owns, so evaluation is a first-party capability.