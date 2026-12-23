# Agent-Eval Harness — API Contract

> Contract artifact for spec node `bawan.evals.harness`.
> Grounding policy: design doc §10 decision #4 / FEATURE-MAP I7 (2026-12-12) —
> **bawan-bundled** (`bawan 自帶`); the interface is defined by this project.
> The maverick `evals.*` architecture (cases, judge, traces, review UI) is
> retained, adapted to bawan's own agent surface.

## 1. Purpose

Run and judge **agent evals** as a first-party capability of bawan, so regressions
in tool selection, argument construction, and answer quality are caught against a
stable case set. bawan ships its own evals; no external eval service is used.

## 2. Scope

- **In:** case definition and seeding, trace capture while an agent runs a case,
  judging a trace against a rubric, and aggregate metrics for review.
- **Out:** model training, online A/B traffic splitting, external eval
  marketplaces, and judging non-agent outputs (e.g. raw market data).

## 3. Operations

- `seed_cases(dataset: CaseDataset) -> SeedResult`
  Load/refresh eval cases (id, agent surface, input, rubric, optional expected
  trace assertions) into the case store.
- `run_case(case_id: str, agent: str) -> Trace`
  Execute the agent against the case input and capture the full tool-call trace.
- `judge(trace: Trace, rubric: Rubric) -> Verdict`
  Score the trace against the rubric with the bundled judge (the Jev LLM judge,
  `bawan.evals.jev`); the judge is pluggable but must implement this contract.
- `run_eval(case_ids: list[str], agent: str) -> EvalRun`
  Batch run + judge; returns per-case verdicts and aggregate metrics.
- `review_dashboard(run_id: str) -> Dashboard`
  Aggregate pass rate, per-surface breakdown, and per-case rationale for human
  review.

### 4.1 Output shape

```
Trace {
  case_id: str
  agent: str
  steps: [ToolCall]          # ordered tool calls with arguments
  final_output: any
}
Verdict {
  case_id: str
  passed: bool
  score: float               # 0..1
  rationale: str             # judge's reasoning, required even on pass
  judge: string              # judge implementation id
}
EvalRun {
  run_id: str
  verdicts: [Verdict]
  pass_rate: float
  by_surface: { surface: float }
}
```

## 5. Invariants

- **I1 — Bundled, no external service.** The harness runs entirely within
  bawan; it never delegates evaluation to an external eval provider.
- **I2 — Pluggable judge.** Any judge implementing `judge(trace, rubric) ->
  Verdict` may be used; the default is the bundled Jev LLM judge.
- **I3 — Deterministic cases.** Case definitions and rubrics are versioned and
  stable; re-running the same case set compares like with like.
- **I4 — Auditable traces.** Every run stores the full trace and the judge's
  rationale; a verdict without a stored trace is invalid.
- **I5 — Rationale always present.** A `Verdict` always carries a non-empty
  `rationale`, pass or fail.

## 6. Error cases

- Unknown `case_id` → error naming the case.
- Judge failure mid-run → the run is marked incomplete; completed verdicts are
  kept, failed cases are listed as `judge_error` (not silently passed).
- Trace missing a required tool call that the rubric asserts → verdict fails
  with the assertion named in the rationale.

## 7. Non-goals

- No cross-project eval sharing; the case set is bawan-specific.
- No automatic regression gating in CI as part of this contract (the harness
  produces the metrics; gating policy lives elsewhere).
