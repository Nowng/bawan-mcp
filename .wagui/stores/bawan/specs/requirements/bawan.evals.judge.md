---
id: bawan.evals.judge
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Trace Judge
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/judge.py
    startLine: 75
    endLine: 98
    digest: sha256:9515fce62364935a20cfe0935253d883eeb4745798b493bea8cfd3c8cc136fb8
    certainty: static
  - path: bawan-mcp/bawan/evals/tool_surface/judge.py
    startLine: 138
    endLine: 167
    digest: sha256:b642331b3179ea5b0590adce7a2fa62efc48da61dc894c434b83432b794b3c4a
    certainty: static
  - path: bawan-mcp/bawan/evals/tool_surface/judge.py
    startLine: 119
    endLine: 135
    digest: sha256:9db6e9ab8abfc6a15f0e24d1f8ac8f143f070dcf7f922c751342e012b04746b6
    certainty: static
  - path: bawan-mcp/bawan/evals/tool_surface/judge.py
    startLine: 101
    endLine: 116
    digest: sha256:80439ddeeaa2764f0fb8f2759a6ee73c11fefc7602a321b7b4e0deff39ff9705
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

WHEN reviewed runs are given with a mode name, THE JUDGE LOADER SHALL return the reviewed traces keyed by case id, each with its trace, run name, and label Fail when the mode's pattern grouping lists the trace under that mode else Pass, skip annotations whose verdict is not pass or fail, and RAISE ValueError when a case id appears in two runs so --run can be used to pick runs; WHEN run with the inputs or score command and a mode, THE JUDGE CLI SHALL select runs via --run or all reviewed runs, load labeled traces, leave the mode's few-shot examples out of scoring, then for inputs write one rendered input file per scored trace into --out, or for score parse --judgments and print the TPR/TNR score JSON with any invalid ids; WHEN labels and judge results are given, THE JUDGE SCORER SHALL score the intersection of labeled and judged ids and return the scored count, human pass and fail counts, true positive rate (judge Pass when the human says Pass), true negative rate (Fail when Fail), the false fail and false pass id lists, and the labeled ids missing results; WHEN a judgments mapping is given, THE JUDGE SCORER SHALL return each judged id's Pass or Fail verdict plus the sorted ids whose result is neither, accepting the bare id map or a saved result file that holds it under a judgments key.

Derives from maverick.evals.tool-surface.judge.load-labeled, maverick.evals.tool-surface.judge.main, maverick.evals.tool-surface.judge.score, maverick.evals.tool-surface.judge.verdicts