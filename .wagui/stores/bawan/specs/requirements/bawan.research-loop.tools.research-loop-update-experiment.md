---
id: bawan.research-loop.tools.research-loop-update-experiment
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Update an experiment's status
sources:
  - path: bawan-mcp/bawan/research_loop/tools.py
    startLine: 98
    endLine: 115
    digest: sha256:8c18384dbb689139a5a1d143265e5ed70e5191734801cac4d6bf8c42aafec561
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

WHEN a caller updates an experiment, THE UPDATE-EXPERIMENT TOOL SHALL move it through the status lifecycle via the ledger service, replacing notes when given, and RETURN the updated experiment; IF the experiment does not exist, THEN it SHALL return an experiment-not-found error payload.