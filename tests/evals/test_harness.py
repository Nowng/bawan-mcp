"""Offline contract tests for bawan.evals.harness (bawan/docs/contracts/evals-harness.md).

No network: the Jev LLM path is exercised with a monkeypatched key + ask();
run_eval is driven with injected runner/judge per contract I2.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bawan.evals import harness as h


def _dataset() -> h.CaseDataset:
    return h.CaseDataset(
        cases=(
            h.Case(
                id="quote-basic",
                surface="stock",
                input="台積電今天股價？",
                rubric=h.Rubric(required_tools=("get_stock_info",), notes="must quote"),
            ),
            h.Case(
                id="screen-momentum",
                surface="screening",
                input="找出動能強的股票",
                rubric=h.Rubric(required_tools=("get_momentum_stocks",)),
            ),
        )
    )


def _runner(case: h.Case, agent: str) -> h.Trace:
    return h.Trace(
        case_id=case.id,
        agent=agent,
        steps=tuple(h.ToolCall(name=t) for t in case.rubric.required_tools),
        final_output="done",
    )


def _ok_judge(trace: h.Trace, rubric: h.Rubric) -> h.Verdict:
    return h.Verdict(
        case_id=trace.case_id, passed=True, score=0.9, rationale="all good", judge="fake"
    )


@pytest.fixture()
def store(tmp_path: Path) -> Path:
    path = tmp_path / "case_store.json"
    h.seed_cases(_dataset(), store=path)
    return path


# --- seed_cases (§3, I3) -------------------------------------------------


def test_seed_cases_fresh_then_refresh(store: Path) -> None:
    again = h.seed_cases(_dataset(), store=store)
    assert (again.seeded, again.refreshed, again.total) == (0, 2, 2)


def test_seed_cases_rejects_incomplete_case(tmp_path: Path) -> None:
    bad = h.CaseDataset(cases=(h.Case(id="x", surface="", input=""),))
    with pytest.raises(h.HarnessError, match="needs id, surface and input"):
        h.seed_cases(bad, store=tmp_path / "s.json")


# --- run_case (§3, §6) ---------------------------------------------------


def test_run_case_unknown_id_names_the_case(store: Path) -> None:
    with pytest.raises(h.HarnessError, match="unknown case id: 'nope'"):
        h.run_case("nope", "claude-code", _runner, store)


def test_run_case_with_injected_runner(store: Path) -> None:
    trace = h.run_case("quote-basic", "claude-code", _runner, store)
    assert trace.case_id == "quote-basic"
    assert [s.name for s in trace.steps] == ["get_stock_info"]


def test_run_case_rejects_wrong_case_trace(store: Path) -> None:
    def bad_runner(case: h.Case, agent: str) -> h.Trace:
        return h.Trace(case_id="other", agent=agent)

    with pytest.raises(h.HarnessError, match="wrong case"):
        h.run_case("quote-basic", "claude-code", bad_runner, store)


def test_run_case_default_runner_explains_controller_boundary(store: Path) -> None:
    with pytest.raises(h.HarnessError, match="no agent runner configured"):
        h.run_case("quote-basic", "claude-code", None, store)


# --- judge (§3, I2, I5, §6 assertion path) -------------------------------


def test_judge_fails_missing_required_tool_without_llm(store: Path) -> None:
    trace = h.Trace(case_id="quote-basic", agent="a", steps=(), final_output="")
    verdict = h.judge(trace, h.Rubric(required_tools=("get_stock_info",)))
    assert verdict.passed is False
    assert verdict.score == 0.0
    assert "get_stock_info" in verdict.rationale  # §6: assertion named in rationale


def test_judge_uses_injected_judge(store: Path) -> None:
    trace = h.Trace(case_id="quote-basic", agent="a")
    verdict = h.judge(trace, h.Rubric(), judge_fn=_ok_judge)
    assert verdict.passed and verdict.judge == "fake"


@pytest.mark.parametrize(
    ("verdict", "match"),
    [
        (h.Verdict(case_id="other", passed=True, score=0.5, rationale="x", judge="f"), "wrong case"),
        (h.Verdict(case_id="quote-basic", passed=True, score=0.5, rationale="  ", judge="f"), "I5"),
        (h.Verdict(case_id="quote-basic", passed=True, score=1.5, rationale="x", judge="f"), "0..1"),
    ],
)
def test_judge_validates_output(verdict: h.Verdict, match: str) -> None:
    trace = h.Trace(case_id="quote-basic", agent="a")

    def bad(trace: h.Trace, rubric: h.Rubric) -> h.Verdict:
        return verdict

    with pytest.raises(h.HarnessError, match=match):
        h.judge(trace, h.Rubric(), judge_fn=bad)


def test_judge_without_key_is_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(h, "_typesafe_key", lambda: None)
    trace = h.Trace(case_id="c", agent="a")
    with pytest.raises(h.HarnessError, match="judge unavailable"):
        h.judge(trace, h.Rubric())


@pytest.mark.parametrize(("noul", "passed", "score"), [(0.2, True, 0.8), (0.7, False, 0.3)])
def test_judge_jev_path_monkeypatched(
    monkeypatch: pytest.MonkeyPatch, noul: float, passed: bool, score: float
) -> None:
    from bawan.evals.tool_surface import jev

    monkeypatch.setattr(h, "_typesafe_key", lambda: "k")
    monkeypatch.setattr(
        jev, "ask", lambda client, key, state: {"answers": {"acts_on_a_guess": {"noul": noul}}}
    )
    trace = h.Trace(case_id="c", agent="a")
    verdict = h.judge(trace, h.Rubric())
    assert verdict.passed is passed
    assert verdict.score == score
    assert verdict.judge == h.JUDGE_ID


def test_judge_jev_unusable_answer(monkeypatch: pytest.MonkeyPatch) -> None:
    from bawan.evals.tool_surface import jev

    monkeypatch.setattr(h, "_typesafe_key", lambda: "k")
    monkeypatch.setattr(jev, "ask", lambda client, key, state: {})
    with pytest.raises(h.HarnessError, match="unusable Jev answer"):
        h.judge(h.Trace(case_id="c", agent="a"), h.Rubric())


# --- run_eval (§3, I4, §6) -----------------------------------------------


def test_run_eval_empty_list() -> None:
    with pytest.raises(h.HarnessError, match="at least one case id"):
        h.run_eval([], "a")


def test_run_eval_unknown_case_fails_fast(store: Path, tmp_path: Path) -> None:
    with pytest.raises(h.HarnessError, match="unknown case id"):
        h.run_eval(["quote-basic", "nope"], "a", runner=_runner, judge_fn=_ok_judge, store=store, runs_dir=tmp_path / "runs")
    assert not (tmp_path / "runs").exists()


def test_run_eval_persists_traces_and_aggregates(store: Path, tmp_path: Path) -> None:
    runs = tmp_path / "runs"

    def mixed_judge(trace: h.Trace, rubric: h.Rubric) -> h.Verdict:
        passed = trace.case_id == "quote-basic"
        return h.Verdict(
            case_id=trace.case_id,
            passed=passed,
            score=0.9 if passed else 0.1,
            rationale="pass" if passed else "fail",
            judge="fake",
        )

    run = h.run_eval(
        ["quote-basic", "screen-momentum"], "a", runner=_runner, judge_fn=mixed_judge,
        store=store, runs_dir=runs,
    )
    assert run.pass_rate == 0.5
    assert run.by_surface == {"screening": 0.0, "stock": 1.0}
    assert not run.incomplete
    run_dir = runs / run.run_id
    doc = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    assert doc["run_id"] == run.run_id
    for case_id in ("quote-basic", "screen-momentum"):
        assert (run_dir / f"trace_{case_id}.json").exists()  # I4
        assert (run_dir / f"verdict_{case_id}.json").exists()


def test_run_eval_judge_failure_marks_incomplete_keeps_verdicts(
    store: Path, tmp_path: Path
) -> None:
    def flaky_judge(trace: h.Trace, rubric: h.Rubric) -> h.Verdict:
        if trace.case_id == "screen-momentum":
            raise RuntimeError("judge exploded")
        return _ok_judge(trace, rubric)

    run = h.run_eval(
        ["quote-basic", "screen-momentum"], "a", runner=_runner, judge_fn=flaky_judge,
        store=store, runs_dir=tmp_path / "runs",
    )
    assert run.incomplete
    assert run.judge_errors == ("screen-momentum",)  # §6: named, not silently passed
    assert [v.case_id for v in run.verdicts] == ["quote-basic"]  # completed kept
    assert run.pass_rate == 0.5  # one case, one verdict


def test_run_eval_dedupes_case_ids(store: Path, tmp_path: Path) -> None:
    run = h.run_eval(
        ["quote-basic", "quote-basic"], "a", runner=_runner, judge_fn=_ok_judge,
        store=store, runs_dir=tmp_path / "runs",
    )
    assert len(run.verdicts) == 1
    assert run.pass_rate == 1.0


# --- review_dashboard (§3, I4) -------------------------------------------


def test_review_dashboard_roundtrip(store: Path, tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    run = h.run_eval(["quote-basic"], "a", runner=_runner, judge_fn=_ok_judge, store=store, runs_dir=runs)
    board = h.review_dashboard(run.run_id, runs_dir=runs)
    assert board.run_id == run.run_id
    assert board.pass_rate == 1.0
    assert board.by_surface == {"stock": 1.0}
    assert board.cases[0]["rationale"] == "all good"
    assert board.cases[0]["surface"] == "stock"


def test_review_dashboard_lists_judge_errors(store: Path, tmp_path: Path) -> None:
    runs = tmp_path / "runs"

    def boom(trace: h.Trace, rubric: h.Rubric) -> h.Verdict:
        raise RuntimeError("no")

    run = h.run_eval(["quote-basic"], "a", runner=_runner, judge_fn=boom, store=store, runs_dir=runs)
    board = h.review_dashboard(run.run_id, runs_dir=runs)
    assert board.cases[0]["rationale"] == "judge_error: no verdict stored"


def test_review_dashboard_unknown_run(tmp_path: Path) -> None:
    with pytest.raises(h.HarnessError, match="unknown run id: 'nope'"):
        h.review_dashboard("nope", runs_dir=tmp_path / "runs")


def test_review_dashboard_verdict_without_trace_is_invalid(store: Path, tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    run = h.run_eval(["quote-basic"], "a", runner=_runner, judge_fn=_ok_judge, store=store, runs_dir=runs)
    (runs / run.run_id / "trace_quote-basic.json").unlink()  # break I4 on purpose
    with pytest.raises(h.HarnessError, match="I4"):
        h.review_dashboard(run.run_id, runs_dir=runs)
