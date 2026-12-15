"""Agent-eval harness — bundled implementation of bawan/docs/contracts/evals-harness.md.

Contract-authored build (spec node bawan.evals.harness; p4-porting-contract.md §0
category 2 — no maverick source): implements the contract's five operations
(seed_cases, run_case, judge, run_eval, review_dashboard), output shapes (§4.1),
invariants I1–I5, and §6 error cases over the ported maverick evals architecture
(cases, judge, traces, review UI).

Design rulings (the contract leaves store/runner mechanics open):
- Case store: a deterministic JSON document (default bawan/evals/case_store.json,
  injectable); seed_cases loads/refreshes cases into it (I3: stable, comparable).
- Agent execution is pluggable: the contract names the agent by string, and in the
  reference architecture the controller spawns the eval client inside Claude Code,
  so the harness cannot launch it itself. The default runner explains this; tests
  and controllers inject a runner returning a Trace.
- The judge is pluggable (I2); the default is the bundled Jev LLM judge
  (bawan.evals.jev), imported lazily so base installs (no httpx) still import this
  module (I1: bundled, never an external eval provider).
- Runs persist full traces + verdicts under bawan/evals/runs/<run_id>/ (I4: a
  verdict without a stored trace is invalid); review_dashboard reads them back.
"""
# P4 build: authored against bawan/docs/contracts/evals-harness.md (spec node bawan.evals.harness).

from __future__ import annotations

import json
import uuid
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
CASE_STORE = HERE / "case_store.json"
RUNS_DIR = HERE / "runs"
JUDGE_ID = "bawan.evals.jev"


class HarnessError(RuntimeError):
    """Contract violation or operator error (unknown case/run, missing key, ...)."""


@dataclass(frozen=True)
class Rubric:
    required_tools: tuple[str, ...] = ()
    notes: str = ""


@dataclass(frozen=True)
class Case:
    id: str
    surface: str
    input: str
    rubric: Rubric = field(default_factory=Rubric)
    expected: tuple[str, ...] = ()


@dataclass(frozen=True)
class CaseDataset:
    cases: tuple[Case, ...]


@dataclass(frozen=True)
class SeedResult:
    seeded: int
    refreshed: int
    total: int


@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: dict[str, Any] = field(default_factory=dict)
    result: Any = None
    is_error: bool = False


@dataclass(frozen=True)
class Trace:
    case_id: str
    agent: str
    steps: tuple[ToolCall, ...] = ()
    final_output: Any = None


@dataclass(frozen=True)
class Verdict:
    case_id: str
    passed: bool
    score: float
    rationale: str
    judge: str


@dataclass(frozen=True)
class EvalRun:
    run_id: str
    verdicts: tuple[Verdict, ...]
    pass_rate: float
    by_surface: dict[str, float]
    incomplete: bool = False
    judge_errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class Dashboard:
    run_id: str
    pass_rate: float
    by_surface: dict[str, float]
    cases: tuple[dict[str, Any], ...]


AgentRunner = Callable[[Case, str], Trace]
JudgeFn = Callable[[Trace, Rubric], Verdict]


def _load_store(store: Path | None = None) -> dict[str, Any]:
    path = store or CASE_STORE
    if not path.exists():
        return {}
    doc = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise HarnessError(f"case store is not a JSON object: {path}")
    return doc


def seed_cases(dataset: CaseDataset, store: Path | None = None) -> SeedResult:
    """Load/refresh eval cases into the case store (contract §3; I3)."""
    doc = _load_store(store)
    seeded = refreshed = 0
    for case in dataset.cases:
        if not case.id or not case.surface or not case.input:
            raise HarnessError(f"case needs id, surface and input: {case!r}")
        if case.id in doc:
            refreshed += 1
        else:
            seeded += 1
        doc[case.id] = {
            "id": case.id,
            "surface": case.surface,
            "input": case.input,
            "rubric": {
                "required_tools": list(case.rubric.required_tools),
                "notes": case.rubric.notes,
            },
            "expected": list(case.expected),
        }
    path = store or CASE_STORE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return SeedResult(seeded=seeded, refreshed=refreshed, total=len(doc))


def _get_case(case_id: str, store: Path | None = None) -> Case:
    doc = _load_store(store)
    if case_id not in doc:
        raise HarnessError(f"unknown case id: {case_id!r}")
    raw = doc[case_id]
    rubric_raw = raw.get("rubric") or {}
    return Case(
        id=raw["id"],
        surface=raw["surface"],
        input=raw["input"],
        rubric=Rubric(tuple(rubric_raw.get("required_tools", ())), rubric_raw.get("notes", "")),
        expected=tuple(raw.get("expected", ())),
    )


def _default_agent_runner(case: Case, agent: str) -> Trace:
    raise HarnessError(
        f"no agent runner configured for case {case.id!r} (agent {agent!r}): the "
        "bundled agent surface is the Claude Code eval client (evals tool_surface "
        "agent_server.py + agent_trace.py), which the controller spawns outside "
        "this process; inject a runner or drive the client flow and convert the "
        "transcript with bawan.evals.tool_surface.agent_trace"
    )


def run_case(
    case_id: str,
    agent: str,
    runner: AgentRunner | None = None,
    store: Path | None = None,
) -> Trace:
    """Execute the agent against the case input and capture the trace (contract §3)."""
    case = _get_case(case_id, store)
    trace = (runner or _default_agent_runner)(case, agent)
    if not isinstance(trace, Trace) or trace.case_id != case_id:
        raise HarnessError(f"runner returned a trace for the wrong case: {trace!r}")
    return trace


def _typesafe_key() -> str | None:
    """TYPESAFE_API_KEY from the repo's .env (same file jev.py reads)."""
    from dotenv import dotenv_values

    return dotenv_values(HERE.parents[2] / ".env").get("TYPESAFE_API_KEY")


def _jev_verdict(trace: Trace, rubric: Rubric, key: str) -> Verdict:
    """Score a trace with the bundled Jev failure-mode question (acts_on_a_guess).

    Semantics mirror bawan.evals.tool_surface.jev: noul >= 0.5 means Fail.
    """
    import httpx

    from bawan.evals.tool_surface import jev

    state = json.dumps(
        {
            "trace": asdict(trace),
            "rubric": {"required_tools": list(rubric.required_tools), "notes": rubric.notes},
        },
        ensure_ascii=False,
        indent=2,
    )
    if jev.estimate_tokens(state) > jev.TOKEN_CAP:
        raise HarnessError(f"trace state would pass the Jev token cap: case {trace.case_id!r}")
    with httpx.Client(timeout=60) as client:
        body = jev.ask(client, key, state)
    try:
        p_yes = float(body["answers"]["acts_on_a_guess"]["noul"])
    except (KeyError, TypeError, ValueError) as exc:
        raise HarnessError(f"unusable Jev answer: {exc!r}") from exc
    passed = p_yes < 0.5
    return Verdict(
        case_id=trace.case_id,
        passed=passed,
        score=round(1.0 - p_yes, 4),
        rationale=(
            f"Jev failure-mode probability {p_yes:.3f} "
            f"({'below' if passed else 'at or above'} the 0.5 Fail threshold)"
        ),
        judge=JUDGE_ID,
    )


def _default_judge(trace: Trace, rubric: Rubric) -> Verdict:
    """Bundled judge (contract §3): rubric assertions first (deterministic),
    then the Jev LLM question when a key is configured."""
    called = {step.name for step in trace.steps}
    missing = [tool for tool in rubric.required_tools if tool not in called]
    if missing:
        named = ", ".join(missing)
        return Verdict(
            case_id=trace.case_id,
            passed=False,
            score=0.0,
            rationale=f"rubric assertion failed: the trace never called {named}",
            judge=JUDGE_ID,
        )
    key = _typesafe_key()
    if not key:
        raise HarnessError(
            "judge unavailable: TYPESAFE_API_KEY is not set in the repo .env; "
            "inject a judge (contract I2) or configure the key"
        )
    return _jev_verdict(trace, rubric, key)


def judge(trace: Trace, rubric: Rubric, *, judge_fn: JudgeFn | None = None) -> Verdict:
    """Score a trace against its rubric (contract §3; I2 pluggable, I5 rationale)."""
    verdict = (judge_fn or _default_judge)(trace, rubric)
    if not isinstance(verdict, Verdict) or verdict.case_id != trace.case_id:
        raise HarnessError(f"judge returned a verdict for the wrong case: {verdict!r}")
    if not verdict.rationale.strip():
        raise HarnessError(f"judge returned an empty rationale (contract I5): {verdict!r}")
    if not 0.0 <= verdict.score <= 1.0:
        raise HarnessError(f"judge score outside 0..1: {verdict!r}")
    return verdict


def _run_dir(run_id: str, runs_dir: Path | None) -> Path:
    return (runs_dir or RUNS_DIR) / run_id


def run_eval(
    case_ids: list[str],
    agent: str,
    *,
    runner: AgentRunner | None = None,
    judge_fn: JudgeFn | None = None,
    store: Path | None = None,
    runs_dir: Path | None = None,
) -> EvalRun:
    """Batch run + judge (contract §3); persists traces and verdicts (I4).

    A judge failure mid-run marks the run incomplete; completed verdicts are
    kept and the failed cases are listed as judge_errors (contract §6).
    """
    if not case_ids:
        raise HarnessError("run_eval needs at least one case id")
    ordered = list(dict.fromkeys(case_ids))
    for case_id in ordered:
        _get_case(case_id, store)  # unknown ids fail fast, naming the case (§6)
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ") + "-" + uuid.uuid4().hex[:6]
    run_directory = _run_dir(run_id, runs_dir)
    run_directory.mkdir(parents=True, exist_ok=True)
    verdicts: list[Verdict] = []
    judge_errors: list[str] = []
    surfaces: dict[str, str] = {}
    for case_id in ordered:
        case = _get_case(case_id, store)
        surfaces[case_id] = case.surface
        try:
            trace = run_case(case_id, agent, runner, store)
            verdict = judge(trace, case.rubric, judge_fn=judge_fn)
        except Exception:  # noqa: BLE001 — §6: judge failure degrades, never aborts
            judge_errors.append(case_id)
            continue
        verdicts.append(verdict)
        (run_directory / f"trace_{case_id}.json").write_text(
            json.dumps(asdict(trace), ensure_ascii=False, indent=2, default=str) + "\n",
            encoding="utf-8",
        )
        (run_directory / f"verdict_{case_id}.json").write_text(
            json.dumps(asdict(verdict), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    passed = sum(1 for v in verdicts if v.passed)
    by_surface: dict[str, list[bool]] = {}
    for cid in ordered:
        surface_verdict = next((v for v in verdicts if v.case_id == cid), None)
        by_surface.setdefault(surfaces[cid], []).append(bool(surface_verdict and surface_verdict.passed))
    surface_rates = {s: round(sum(results) / len(results), 4) for s, results in sorted(by_surface.items())}
    run_doc = {
        "run_id": run_id,
        "agent": agent,
        "pass_rate": round(passed / len(ordered), 4),
        "by_surface": surface_rates,
        "surfaces": surfaces,
        "verdicts": [asdict(v) for v in verdicts],
        "judge_errors": judge_errors,
        "incomplete": bool(judge_errors),
    }
    (run_directory / "run.json").write_text(
        json.dumps(run_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return EvalRun(
        run_id=run_id,
        verdicts=tuple(verdicts),
        pass_rate=run_doc["pass_rate"],
        by_surface=surface_rates,
        incomplete=bool(judge_errors),
        judge_errors=tuple(judge_errors),
    )


def review_dashboard(run_id: str, *, runs_dir: Path | None = None) -> Dashboard:
    """Aggregate a stored run for human review (contract §3; I4: verdicts
    without a stored trace are invalid)."""
    run_file = _run_dir(run_id, runs_dir) / "run.json"
    if not run_file.exists():
        raise HarnessError(f"unknown run id: {run_id!r}")
    doc = json.loads(run_file.read_text(encoding="utf-8"))
    surfaces = doc.get("surfaces", {})
    cases: list[dict[str, Any]] = []
    for verdict in doc["verdicts"]:
        trace_file = _run_dir(run_id, runs_dir) / f"trace_{verdict['case_id']}.json"
        if not trace_file.exists():
            raise HarnessError(
                f"run {run_id!r}: verdict without a stored trace is invalid (I4): "
                f"{verdict['case_id']!r}"
            )
        cases.append(
            {
                "case_id": verdict["case_id"],
                "surface": surfaces.get(verdict["case_id"], "unknown"),
                "passed": verdict["passed"],
                "score": verdict["score"],
                "rationale": verdict["rationale"],
                "judge": verdict["judge"],
            }
        )
    for case_id in doc.get("judge_errors", ()):
        cases.append({"case_id": case_id, "surface": surfaces.get(case_id, "unknown"), "passed": False,
                      "score": 0.0, "rationale": "judge_error: no verdict stored", "judge": ""})
    return Dashboard(
        run_id=doc["run_id"],
        pass_rate=doc["pass_rate"],
        by_surface=doc["by_surface"],
        cases=tuple(cases),
    )


__all__ = [
    "AgentRunner",
    "Case",
    "CaseDataset",
    "Dashboard",
    "EvalRun",
    "HarnessError",
    "JudgeFn",
    "Rubric",
    "SeedResult",
    "ToolCall",
    "Trace",
    "Verdict",
    "judge",
    "review_dashboard",
    "run_case",
    "run_eval",
    "seed_cases",
]
