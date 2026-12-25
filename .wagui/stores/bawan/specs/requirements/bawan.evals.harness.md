---
id: bawan.evals.harness
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Agent-eval harness
sources:
  - path: bawan/docs/contracts/evals-harness.md
    startLine: 1
    endLine: 87
    digest: sha256:0b851855c37b96521aa6a920ee177b154657db44cb0af9d820a5dcf3be539f3b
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

WHEN an eval case is run against an agent, THE EVALS HARNESS SHALL execute the agent, capture the full tool-call trace, and judge the trace against the case rubric with the bundled pluggable judge, returning a pass/fail verdict with a non-empty rationale; WHEN the judge fails for a case, THE EVALS HARNESS SHALL mark the run incomplete and list the case as a judge error rather than silently passing it.