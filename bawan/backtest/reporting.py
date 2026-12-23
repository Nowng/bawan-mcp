"""A4 report port — self-contained HTML backtest reports (plotly + jinja2).

Ported from parallel-rtk ``report.py`` + ``templates/report.html.j2`` (C7),
per design ``2026-12-22-bawan-rtk-integration-design.md`` §A4. Adaptations
from the rtk original (everything else is verbatim):

- ``_adapt`` accepts BOTH result shapes: the bawan ``BacktestResult``
  (``.metrics`` / ``.equity_curve`` / ``.drawdown_series``, bawan field
  names, dict curves) and the rtk structural stub (``.stats`` /
  ``.equity`` / ``.returns``, rtk stats keys, Series curves). The bawan
  path maps field names -> rtk stats keys (``annual_return`` ->
  ``annualized_return``, ``sharpe_ratio`` -> ``sharpe``, ``sortino_ratio``
  -> ``sortino``, ``total_trades`` -> ``num_trades``; ``profit_factor``
  None -> NaN); the rtk path passes the 8 keys through (normalizing a
  None ``profit_factor`` to NaN).
- ``DEFAULT_OUT_DIR`` is CWD-relative ``reports/`` (Q-D convention), not
  the rtk package-parent path.
- ``_drawdown_figure`` takes the drawdown Series directly — the adapter
  converts the ``drawdown_series`` dict (rtk computed it from equity
  inside the figure function).
- ``_comparison_figure`` and the ``comparison`` parameter are dropped
  (design: three plotly figure functions).
- Chart data never leaves this module: the tool returns stats + path only.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from jinja2 import Environment, FileSystemLoader

#: default output directory — CWD-relative ``reports/`` (Q-D convention)
DEFAULT_OUT_DIR = Path("reports")

#: metric suite rendered in the stats table and returned in the payload
METRICS = (
    "total_return", "annualized_return", "sharpe", "sortino",
    "max_drawdown", "win_rate", "profit_factor", "num_trades",
)

_PCT_METRICS = frozenset(("total_return", "annualized_return",
                          "max_drawdown", "win_rate"))
_MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                 "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

_TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"

_Result = object  # bawan BacktestResult or rtk structural stub (see _adapt)


class _ReportData(NamedTuple):
    """Normalized report inputs: one stats dict + three curve Series."""

    stats: dict
    equity: pd.Series
    dd: pd.Series
    returns: pd.Series


def drawdown_series(equity: pd.Series) -> pd.Series:
    """Drawdown of the equity curve: ``equity / running_peak - 1``.

    Same semantics as vectorbt's drawdown series: 0 at new peaks,
    negative elsewhere, never positive.
    """
    return equity / equity.cummax() - 1.0


def monthly_returns(returns: pd.Series) -> pd.DataFrame:
    """Calendar-month compounded returns as a year × month frame.

    Each cell compounds that month's per-bar returns:
    ``prod(1 + r) - 1``. Months without data stay NaN. Returns an empty
    frame for empty input.
    """
    if returns.empty:
        return pd.DataFrame()
    index = pd.DatetimeIndex(pd.to_datetime(returns.index))
    acc: dict[tuple[int, int], float] = {}
    for (year, month), value in zip(zip(index.year, index.month, strict=True),
                                    returns.tolist(), strict=True):
        if pd.isna(value):
            continue
        acc[(year, month)] = acc.get((year, month), 1.0) * (1.0 + float(value))
    years = sorted({y for y, _ in acc})
    months = sorted({mo for _, mo in acc})
    grid = pd.DataFrame(np.nan, index=years, columns=months, dtype=float)
    for (year, month), factor in acc.items():
        grid.loc[year, month] = factor - 1.0
    return grid


def _as_series(curve) -> pd.Series:
    """Dict curve -> float Series; a Series passes through (cast to float)."""
    if isinstance(curve, pd.Series):
        return curve.astype(float)
    return pd.Series(dict(curve), dtype=float)


def _adapt(result: _Result) -> _ReportData:
    """Normalize a bawan ``BacktestResult`` or an rtk structural stub.

    Dispatches on the presence of ``.metrics`` (bawan shape). The bawan
    path maps its field names onto the rtk stats keys and derives
    per-bar returns from the equity curve; the rtk path passes its stats
    keys through and normalizes a ``None`` profit factor to NaN.
    """
    if hasattr(result, "metrics"):  # bawan BacktestResult shape
        m = result.metrics  # type: attr: object
        stats = {
            "total_return": float(m.total_return),
            "annualized_return": float(m.annual_return),
            "sharpe": float(m.sharpe_ratio),
            "sortino": float(m.sortino_ratio),
            "max_drawdown": float(m.max_drawdown),
            "win_rate": float(m.win_rate),
            "profit_factor": (float(m.profit_factor)
                              if m.profit_factor is not None else float("nan")),
            "num_trades": int(m.total_trades),
        }
        equity = _as_series(result.equity_curve)
        returns = equity.pct_change()
        dd_source = getattr(result, "drawdown_series", None)
        dd = (_as_series(dd_source) if dd_source is not None
              else drawdown_series(equity))
    else:  # rtk structural stub shape: .stats / .equity / .returns
        stats = dict(result.stats)  # type: attr: object
        missing = [key for key in METRICS if key not in stats]
        if missing:
            raise ValueError(f"result stats missing keys: {missing}")
        if stats["profit_factor"] is None:
            stats["profit_factor"] = float("nan")
        equity = _as_series(result.equity)
        returns = _as_series(result.returns)
        dd = drawdown_series(equity)
    return _ReportData(stats=stats, equity=equity, dd=dd, returns=returns)


def _format_stats(stats: dict) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    for key in METRICS:
        value = stats[key]
        if key == "num_trades":
            text = f"{int(value)}"
        elif key in _PCT_METRICS:
            text = f"{100.0 * float(value):.2f}%"
        else:
            text = f"{float(value):.3f}"
        rows.append((key, text))
    return rows


def _equity_figure(equity: pd.Series, *, embed_plotlyjs: bool) -> str:
    fig = go.Figure(go.Scatter(x=list(equity.index), y=equity.tolist(),
                               mode="lines", name="equity"))
    fig.update_layout(margin={"t": 24, "b": 24}, yaxis_title="equity",
                      showlegend=False)
    return fig.to_html(full_html=False, include_plotlyjs=embed_plotlyjs)


def _drawdown_figure(dd: pd.Series) -> str:
    fig = go.Figure(go.Scatter(x=list(dd.index), y=dd.tolist(),
                               fill="tozeroy", name="drawdown"))
    fig.update_layout(margin={"t": 24, "b": 24}, yaxis_title="drawdown",
                      showlegend=False)
    return fig.to_html(full_html=False, include_plotlyjs=False)


def _heatmap_figure(monthly: pd.DataFrame) -> str:
    fig = go.Figure(go.Heatmap(
        z=monthly.to_numpy(),
        x=_MONTH_LABELS,
        y=[str(y) for y in monthly.index],
        colorscale="RdYlGn",
        colorbar={"title": "return"},
    ))
    fig.update_layout(margin={"t": 24, "b": 24})
    return fig.to_html(full_html=False, include_plotlyjs=False)


def render_report_html(data: _ReportData, *, strategy: str, symbol: str,
                       timestamp: str) -> str:
    """Render the full self-contained HTML report string."""
    env = Environment(loader=FileSystemLoader(_TEMPLATE_DIR),
                      autoescape=True)
    template = env.get_template("report.html.j2")
    return template.render(
        strategy=strategy,
        symbol=symbol,
        timestamp=timestamp,
        stats_rows=_format_stats(data.stats),
        equity_div=_equity_figure(data.equity, embed_plotlyjs=True),
        drawdown_div=_drawdown_figure(data.dd),
        heatmap_div=_heatmap_figure(monthly_returns(data.returns)),
    )


def _check_label(name: str, value: str) -> None:
    if (not isinstance(value, str) or not value.strip()
            or "/" in value or "\\" in value or ".." in value):
        raise ValueError(
            f"{name} must be a non-empty label without path separators, "
            f"got {value!r}"
        )


def generate_report(result: _Result, *, strategy: str, symbol: str,
                    timestamp: str | None = None,
                    out_dir: Path | str | None = None) -> dict:
    """Write the HTML report and return the concise payload (design §A4).

    Parameters
    ----------
    result : bawan ``BacktestResult`` or an rtk structural stub (see
        :func:`_adapt` for both accepted shapes).
    strategy, symbol : filename label parts (Q-D convention); must be
        non-empty and free of path separators.
    timestamp : ``YYYYMMDDTHHMMSS`` stamp; defaults to local now.
    out_dir : output directory; defaults to CWD-relative ``reports/``.

    Returns
    -------
    dict with ``path``, ``strategy``, ``symbol``, ``timestamp`` and the
    concise ``stats`` (8-metric suite). Chart data never leaves this
    module.
    """
    _check_label("strategy", strategy)
    _check_label("symbol", symbol)
    stamp = timestamp or datetime.now().strftime("%Y%m%dT%H%M%S")
    target = Path(out_dir) if out_dir is not None else DEFAULT_OUT_DIR
    target.mkdir(parents=True, exist_ok=True)
    data = _adapt(result)
    html = render_report_html(data, strategy=strategy, symbol=symbol,
                              timestamp=stamp)
    path = target / f"{stamp}_{strategy}_{symbol}.html"
    path.write_text(html, encoding="utf-8")
    return {
        "path": str(path),
        "strategy": strategy,
        "symbol": symbol,
        "timestamp": stamp,
        "stats": {key: data.stats[key] for key in METRICS},
    }
