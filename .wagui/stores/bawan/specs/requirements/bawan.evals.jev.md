---
id: bawan.evals.jev
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Jev LLM Judge
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/jev.py
    startLine: 73
    endLine: 84
    digest: sha256:c0f06e63c4d79ae8a539d809b7344691595348f0568c77132f509f1e96309550
    certainty: static
  - path: bawan-mcp/bawan/evals/tool_surface/jev.py
    startLine: 100
    endLine: 150
    digest: sha256:6ae34e0faf2b8d9bb2d87e287d9e275fe5f6a3fba04594c08b213406f6a6a191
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

WHEN a rendered trace state is submitted, THE JEV CLIENT SHALL POST it with the Bearer API key to the Typesafe systemone endpoint using the jev-latest model and the acts_on_a_guess question, raise on HTTP errors, and RETURN the parsed JSON response; WHEN run with --inputs and --out, THE JEV RUNNER SHALL exit 2 unless TYPESAFE_API_KEY is set in the repo .env, resume from an existing output document skipping already-judged traces, stop before any trace whose estimated tokens would pass the 1,000,000 input-token cap, ask Jev per trace mapping a yes probability of 0.5 or higher to Fail else Pass, save after every trace so an interrupted run loses nothing paid for, and record per-trace errors in the document.

Derives from maverick.evals.tool-surface.jev.ask, maverick.evals.tool-surface.jev.main