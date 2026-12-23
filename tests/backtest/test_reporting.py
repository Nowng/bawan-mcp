"""A4 report port tests (design §A4; rtk ``report.py`` verbatim port + adapter layer).

Covers plan Task 3 step 1:
① structural stub result (bawan field names / rtk-type stats keys + dict curves) ->
   ``generate_report`` produces the HTML file; returned stats map the 8 keys correctly
   (incl. ``profit_factor`` None -> NaN)
② HTML contains the equity / drawdown / heatmap / monthly / stats five sections
   (asserted by section id / heading strings)
③ ``_check_label`` rejects ``""`` / ``".."`` / ``"/"`` / ``"a/b"``
④ ``out_dir`` defaults to ``"reports"`` (CWD-relative)
⑤ ``backtest/tools.py`` top level never imports reporting (source AST assertion --
   the lazy-import contract; plotly/jinja2 only resolve inside the extra gate)
⑥ a real bawan ``BacktestResult`` (existing field names) renders too (two shapes)
"""
import ast
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from bawan.backtest.reporting import (
    METRICS,
    _check_label,
    drawdown_series,
    generate_report,
    monthly_returns,
)

_N = 120


def _dates(n=_N):
    return pd.bdate_range("2024-01-02", periods=n).strftime("%Y-%m-%d").tolist()


def _equity_dict(n=_N, seed=7):
    rng = np.random.default_rng(seed)
    prices = 100.0 * np.exp(np.cumsum(rng.normal(0.0004, 0.01, n)))
    return {d: round(10000.0 * float(p) / 100.0, 2)
            for d, p in zip(_dates(n), prices, strict=True)}


def _drawdown_dict(equity):
    eq = pd.Series(equity)
    return (eq / eq.cummax() - 1.0).round(6).to_dict()


def _bawan_metrics(**overrides):
    from bawan.backtest.types import BacktestMetrics

    defaults = {
        "total_return": 0.15, "annual_return": 0.12, "sharpe_ratio": 1.4,
        "sortino_ratio": 2.1, "calmar_ratio": 1.5, "max_drawdown": -0.08,
        "win_rate": 0.55, "profit_factor": None, "expectancy": 0.01,
        "total_trades": 42, "winning_trades": 23, "losing_trades": 19,
        "avg_win": 1.0, "avg_loss": -0.8, "best_trade": 3.0, "worst_trade": -2.0,
        "avg_duration": 5.0, "kelly_criterion": 0.1, "recovery_factor": 1.0,
        "risk_reward_ratio": 1.5,
    }
    defaults.update(overrides)
    return BacktestMetrics(**defaults)


def _bawan_stub(profit_factor=None):
    """rtk structural stub carrying bawan field names (``.metrics`` shape)."""
    equity = _equity_dict()
    return SimpleNamespace(
        metrics=_bawan_metrics(profit_factor=profit_factor),
        equity_curve=equity,
        drawdown_series=_drawdown_dict(equity),
    )


def _rtk_stub(profit_factor=1.8):
    """rtk structural stub: rtk-type stats keys + Series curves."""
    equity = pd.Series(_equity_dict(), dtype=float)
    equity.index = pd.DatetimeIndex(equity.index)
    stats = {
        "total_return": 0.15, "annualized_return": 0.12, "sharpe": 1.4,
        "sortino": 2.1, "max_drawdown": -0.08, "win_rate": 0.55,
        "profit_factor": profit_factor, "num_trades": 42,
    }
    return SimpleNamespace(stats=stats, equity=equity, returns=equity.pct_change())


def _bawan_result():
    """⑥ A real bawan ``BacktestResult`` (the production shape)."""
    from bawan.backtest.types import BacktestResult

    equity = _equity_dict()
    return BacktestResult(
        symbol="2330",
        strategy="sma_cross",
        parameters={"fast_period": 5, "slow_period": 20},
        metrics=_bawan_metrics(profit_factor=1.8),
        trades=[],
        equity_curve=equity,
        drawdown_series=_drawdown_dict(equity),
        start_date=min(equity),
        end_date=max(equity),
        initial_capital=10000.0,
    )


# -- ① stats mapping ------------------------------------------------------

def test_generate_report_maps_bawan_field_names(tmp_path):
    payload = generate_report(
        _bawan_stub(), strategy="sma_cross", symbol="2330",
        timestamp="20261222T120000", out_dir=tmp_path,
    )
    assert set(payload) == {"path", "strategy", "symbol", "timestamp", "stats"}
    stats = payload["stats"]
    assert set(stats) == set(METRICS)
    assert stats["total_return"] == 0.15
    assert stats["annualized_return"] == 0.12  # annual_return -> annualized_return
    assert stats["sharpe"] == 1.4              # sharpe_ratio -> sharpe
    assert stats["sortino"] == 2.1             # sortino_ratio -> sortino
    assert stats["max_drawdown"] == -0.08
    assert stats["win_rate"] == 0.55
    assert stats["num_trades"] == 42           # total_trades -> num_trades
    assert math.isnan(stats["profit_factor"])  # None -> NaN
    path = Path(payload["path"])
    assert path.name == "20261222T120000_sma_cross_2330.html"
    assert path.exists()


def test_generate_report_rtk_shape_passthrough(tmp_path):
    payload = generate_report(
        _rtk_stub(), strategy="ma_cross", symbol="2330",
        timestamp="20261222T120000", out_dir=tmp_path,
    )
    stats = payload["stats"]
    assert set(stats) == set(METRICS)
    assert stats["sharpe"] == 1.4
    assert stats["profit_factor"] == 1.8
    assert Path(payload["path"]).exists()


def test_generate_report_rtk_shape_none_profit_factor(tmp_path):
    payload = generate_report(
        _rtk_stub(profit_factor=None), strategy="ma_cross", symbol="2330",
        out_dir=tmp_path,
    )
    assert math.isnan(payload["stats"]["profit_factor"])


# -- ② rendered sections ---------------------------------------------------

def test_html_contains_five_sections(tmp_path):
    payload = generate_report(
        _bawan_stub(), strategy="sma_cross", symbol="2330", out_dir=tmp_path,
    )
    html = Path(payload["path"]).read_text(encoding="utf-8")
    for marker in (
        'id="stats"', 'id="equity"', 'id="drawdown"', 'id="heatmap"',
        "Monthly returns",
    ):
        assert marker in html, marker
    assert "plotly" in html  # self-contained: chart divs embedded


# -- ③ label validation ----------------------------------------------------

@pytest.mark.parametrize("bad", ["", "   ", "..", "/", "\\", "a/b", "a\\b", "../x"])
def test_check_label_rejects(bad):
    with pytest.raises(ValueError):
        _check_label("strategy", bad)


def test_check_label_accepts_plain_names():
    _check_label("strategy", "sma_cross")
    _check_label("symbol", "2330")


def test_generate_report_rejects_path_separator_symbol(tmp_path):
    with pytest.raises(ValueError):
        generate_report(
            _bawan_stub(), strategy="sma_cross", symbol="a/b", out_dir=tmp_path,
        )


# -- ④ default output directory --------------------------------------------

def test_default_out_dir_is_cwd_relative(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    payload = generate_report(
        _bawan_stub(), strategy="sma_cross", symbol="2330",
    )
    name = Path(payload["path"]).name
    assert not Path(payload["path"]).is_absolute()
    assert payload["path"] == str(Path("reports") / name)
    assert (tmp_path / "reports" / name).exists()


# -- ⑤ lazy-import contract --------------------------------------------------

def test_tools_top_level_never_imports_reporting():
    source = (
        Path(__file__).resolve().parents[2] / "bawan" / "backtest" / "tools.py"
    ).read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in tree.body:  # module body only; function-level lazy import is the contract
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or ""]
        else:
            continue
        assert not any("reporting" in name for name in names), (
            f"tools.py top level must not import reporting: {names}"
        )


# -- ⑥ real bawan result shape ----------------------------------------------

def test_real_bawan_result_renders(tmp_path):
    payload = generate_report(
        _bawan_result(), strategy="sma_cross", symbol="2330", out_dir=tmp_path,
    )
    assert payload["stats"]["profit_factor"] == 1.8
    html = Path(payload["path"]).read_text(encoding="utf-8")
    assert 'id="equity"' in html
    assert "Monthly returns" in html


# -- ported-math fidelity ------------------------------------------------------

def test_drawdown_series_semantics():
    equity = pd.Series([100.0, 120.0, 90.0, 110.0])
    dd = drawdown_series(equity)
    assert dd.iloc[0] == 0.0
    assert dd.iloc[1] == 0.0  # new peak
    assert dd.iloc[2] == pytest.approx(90.0 / 120.0 - 1.0)
    assert dd.iloc[3] == pytest.approx(110.0 / 120.0 - 1.0)
    assert (dd <= 0).all()


def test_monthly_returns_compounds():
    idx = pd.DatetimeIndex(["2024-01-01", "2024-01-02", "2024-02-01"])
    returns = pd.Series([0.1, 0.1, -0.5], index=idx)
    frame = monthly_returns(returns)
    assert frame.loc[2024, 1] == pytest.approx(1.1 * 1.1 - 1.0)
    assert frame.loc[2024, 2] == pytest.approx(-0.5)


def test_monthly_returns_empty():
    assert monthly_returns(pd.Series([], dtype=float)).empty


# -- tool wiring (end-to-end through the lazy import) -------------------------

async def test_tool_end_to_end_lazy_render(tmp_path, monkeypatch):
    from bawan.backtest import tools

    class FakeService:
        async def run_backtest(self, symbol, **kwargs):
            return _bawan_result()

    monkeypatch.setattr(tools, "_require_service", lambda: FakeService())
    payload = await tools.backtesting_generate_report(
        "2330", strategy="sma_cross", out_dir=str(tmp_path),
    )
    assert payload["status"] == "success"
    assert set(payload["stats"]) == set(METRICS)
    assert Path(payload["path"]).exists()


async def test_tool_error_contract(monkeypatch):
    from bawan.backtest import tools

    class BoomService:
        async def run_backtest(self, symbol, **kwargs):
            raise RuntimeError("boom")

    monkeypatch.setattr(tools, "_require_service", lambda: BoomService())
    payload = await tools.backtesting_generate_report("2330")
    assert payload == {"status": "error", "error": "boom"}
