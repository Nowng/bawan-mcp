# Phase 1a (2026-12-18-bawan-phase1-indicators-universe-plan.md §1R): TA-Lib 指標引擎.
# New module — not a port. Optional extra `indicators` (TA-Lib>=0.8.4); the absence
# contract lives in register_tools() (bawan/technical/__init__.py), mirroring
# backtest/research: zero talib tools + one warning when the extra is absent.

"""TA-Lib indicator engine (Phase 1a 指標引擎): catalog + curated compute tools.

Two MCP tools land here:

* ``technical_indicator_info`` — catalog over ``talib.get_function_groups()``: every
  TA-Lib group/function, which ones bawan curates for compute, and each curated
  function's required inputs, outputs, default parameters and warmup floor.
* ``technical_compute_indicator`` — dispatch over the curated subset (~40 functions
  across moving averages / momentum / volume / volatility / DI families) with OHLCV
  validation, warmup handling and full-length aligned output series.

Price-history seam: same ``PriceHistorySource`` Protocol as ``TechnicalService``
(``configure()`` injects a ``PriceHistoryAdapter``-shaped source). Fetch window floors
at ``_MIN_HISTORY_CALENDAR_DAYS`` (mirror of service.py:74) so short ``days`` requests
still clear the warmup floor.

ddof 政策 (unified, plan §1R): this module standardises on TA-Lib's native
**population** standard deviation (ddof=0) for BBANDS/STDDEV. The legacy pandas frame
tool ``frame_indicators.bollinger`` uses pandas' **sample** stdev (ddof=1); the two
relate by ``sigma_sample = sigma_population * sqrt(n / (n - 1))``. Parity fixtures
under ``tests/technical/fixtures/`` replay both conventions on shared synthetic data.

TA-Lib is imported lazily inside tool bodies — this module imports cleanly without the
extra installed, so the wiring can probe :func:`talib_available` and skip registration.
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, timedelta
from typing import TYPE_CHECKING, Any

import numpy as np

from .config import get_technical_settings

if TYPE_CHECKING:
    from ..platform.registry import ToolRegistrar
    from .price_adapter import PriceHistorySource

logger = logging.getLogger(__name__)

_READ_ONLY_ANNOTATIONS = {"read_only_hint": True}

# service.py:74 — fetch at least this many calendar days so short `days` requests
# still clear the warmup floor of the longest curated indicators.
_MIN_HISTORY_CALENDAR_DAYS = 400

# Unified ddof policy (see module docstring): TA-Lib population std (ddof=0); legacy
# frame_indicators.bollinger is ddof=1. Parity fixtures align them under this policy.
_DDOF_POLICY = (
    "population standard deviation (ddof=0), matching TA-Lib's native BBANDS/STDDEV; "
    "the legacy pandas frame tool technical_get_full_technical_analysis "
    "(frame_indicators.bollinger) uses sample stdev ddof=1, related by "
    "sigma_sample = sigma_population * sqrt(n/(n-1))"
)

_source: "PriceHistorySource | None" = None


def configure(source: "PriceHistorySource") -> None:
    """Inject the price-history source (same seam shape as ``ta_tools.configure``)."""
    global _source
    _source = source


def _require_source() -> "PriceHistorySource":
    if _source is None:
        raise RuntimeError("technical.talib_tools: configure(source) was not called")
    return _source


def talib_available() -> bool:
    """True when the optional ``indicators`` extra (TA-Lib) is importable."""
    try:
        import talib  # noqa: F401
    except ImportError:
        return False
    return True


# ---------------------------------------------------------------------------
# Curated indicator specs
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _IndicatorSpec:
    """One curated TA-Lib function: inputs, outputs, defaults and warmup floor.

    ``inputs`` are frame roles in TA-Lib positional order (roles map to the prepared
    OHLCV frame columns Close/High/Low/Volume). ``defaults`` are the effective
    parameters always passed explicitly to TA-Lib (so TA-Lib's own int-sentinel
    defaults never apply). ``param_map`` maps tool parameters to TA-Lib kwarg names.
    ``warmup`` returns the minimum bar count for the given effective params — the
    first TA-Lib-valid index probed empirically, plus a small conservative margin.
    """

    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    defaults: dict[str, Any]
    param_map: dict[str, str]
    warmup: Callable[[dict[str, Any]], int]


_TP = {"period": "timeperiod"}  # the common single-period parameter map
_HLC = ("high", "low", "close")

_SPECS: dict[str, _IndicatorSpec] = {
    # Moving averages
    "SMA": _IndicatorSpec(("close",), ("sma",), {"timeperiod": 30}, _TP, lambda q: q["timeperiod"]),
    "EMA": _IndicatorSpec(("close",), ("ema",), {"timeperiod": 30}, _TP, lambda q: q["timeperiod"]),
    "WMA": _IndicatorSpec(("close",), ("wma",), {"timeperiod": 30}, _TP, lambda q: q["timeperiod"]),
    "DEMA": _IndicatorSpec(
        ("close",), ("dema",), {"timeperiod": 30}, _TP, lambda q: 2 * q["timeperiod"]
    ),
    "TEMA": _IndicatorSpec(
        ("close",), ("tema",), {"timeperiod": 30}, _TP, lambda q: 3 * q["timeperiod"]
    ),
    "TRIMA": _IndicatorSpec(
        ("close",), ("trima",), {"timeperiod": 30}, _TP, lambda q: q["timeperiod"]
    ),
    "KAMA": _IndicatorSpec(
        ("close",), ("kama",), {"timeperiod": 30}, _TP, lambda q: q["timeperiod"] + 1
    ),
    "HMA": _IndicatorSpec(
        ("close",), ("hma",), {"timeperiod": 20}, _TP, lambda q: q["timeperiod"] + 5
    ),
    "T3": _IndicatorSpec(
        ("close",), ("t3",), {"timeperiod": 5, "vfactor": 0.7}, _TP, lambda q: 5 * q["timeperiod"]
    ),
    "MAMA": _IndicatorSpec(
        ("close",), ("mama", "fama"), {"fastlimit": 0.5, "slowlimit": 0.05}, {}, lambda q: 40
    ),
    "VWMA": _IndicatorSpec(
        ("close", "volume"), ("vwma",), {"timeperiod": 30}, _TP, lambda q: q["timeperiod"]
    ),
    # Momentum / oscillators
    "RSI": _IndicatorSpec(
        ("close",), ("rsi",), {"timeperiod": 14}, _TP, lambda q: q["timeperiod"] + 1
    ),
    "STOCH": _IndicatorSpec(
        _HLC,
        ("slowk", "slowd"),
        {"fastk_period": 14, "slowk_period": 3, "slowd_period": 3},
        {"period": "fastk_period", "slowperiod": "slowk_period", "signalperiod": "slowd_period"},
        lambda q: q["fastk_period"] + q["slowk_period"] + q["slowd_period"],
    ),
    "STOCHF": _IndicatorSpec(
        _HLC,
        ("fastk", "fastd"),
        {"fastk_period": 14, "fastd_period": 3},
        {"period": "fastk_period", "signalperiod": "fastd_period"},
        lambda q: q["fastk_period"] + q["fastd_period"],
    ),
    "WILLR": _IndicatorSpec(
        _HLC, ("willr",), {"timeperiod": 14}, _TP, lambda q: q["timeperiod"] + 1
    ),
    "CCI": _IndicatorSpec(_HLC, ("cci",), {"timeperiod": 14}, _TP, lambda q: 2 * q["timeperiod"]),
    "ROC": _IndicatorSpec(
        ("close",), ("roc",), {"timeperiod": 10}, _TP, lambda q: q["timeperiod"] + 1
    ),
    # MOM is what other libraries call MTM (momentum = close - close[n]).
    "MOM": _IndicatorSpec(
        ("close",), ("mom",), {"timeperiod": 10}, _TP, lambda q: q["timeperiod"] + 1
    ),
    "CMO": _IndicatorSpec(
        ("close",), ("cmo",), {"timeperiod": 14}, _TP, lambda q: q["timeperiod"] + 1
    ),
    "PSY": _IndicatorSpec(
        ("close",), ("psy",), {"timeperiod": 12}, _TP, lambda q: q["timeperiod"] + 1
    ),
    "APO": _IndicatorSpec(
        ("close",),
        ("apo",),
        {"fastperiod": 12, "slowperiod": 26, "matype": 0},
        {"fastperiod": "fastperiod", "slowperiod": "slowperiod", "matype": "matype"},
        lambda q: q["slowperiod"],
    ),
    "PPO": _IndicatorSpec(
        ("close",),
        ("ppo",),
        {"fastperiod": 12, "slowperiod": 26, "matype": 0},
        {"fastperiod": "fastperiod", "slowperiod": "slowperiod", "matype": "matype"},
        lambda q: q["slowperiod"],
    ),
    "TSI": _IndicatorSpec(
        ("close",),
        ("tsi",),
        {"firstperiod": 13, "secondperiod": 27},
        {"fastperiod": "firstperiod", "slowperiod": "secondperiod"},
        lambda q: q["firstperiod"] + q["secondperiod"],
    ),
    # Volume
    "OBV": _IndicatorSpec(("close", "volume"), ("obv",), {}, {}, lambda q: 2),
    "AD": _IndicatorSpec(_HLC + ("volume",), ("ad",), {}, {}, lambda q: 2),
    "ADOSC": _IndicatorSpec(
        _HLC + ("volume",),
        ("adosc",),
        {"fastperiod": 3, "slowperiod": 10},
        {"fastperiod": "fastperiod", "slowperiod": "slowperiod"},
        lambda q: q["slowperiod"],
    ),
    "MFI": _IndicatorSpec(
        _HLC + ("volume",), ("mfi",), {"timeperiod": 14}, _TP, lambda q: q["timeperiod"] + 1
    ),
    "CMF": _IndicatorSpec(
        _HLC + ("volume",), ("cmf",), {"timeperiod": 20}, _TP, lambda q: q["timeperiod"]
    ),
    # Volatility / channels
    "BBANDS": _IndicatorSpec(
        ("close",),
        ("upper", "middle", "lower"),
        {"timeperiod": 20, "nbdevup": 2.0, "nbdevdn": 2.0, "matype": 0},
        {"period": "timeperiod", "nbdevup": "nbdevup", "nbdevdn": "nbdevdn", "matype": "matype"},
        lambda q: q["timeperiod"],
    ),
    "STDDEV": _IndicatorSpec(
        ("close",), ("stddev",), {"timeperiod": 5, "nbdev": 1.0}, _TP, lambda q: q["timeperiod"]
    ),
    "ATR": _IndicatorSpec(_HLC, ("atr",), {"timeperiod": 14}, _TP, lambda q: q["timeperiod"] + 1),
    "NATR": _IndicatorSpec(_HLC, ("natr",), {"timeperiod": 14}, _TP, lambda q: q["timeperiod"] + 1),
    "TRANGE": _IndicatorSpec(_HLC, ("trange",), {}, {}, lambda q: 2),
    "SAR": _IndicatorSpec(
        ("high", "low"), ("sar",), {"acceleration": 0.02, "maximum": 0.2}, {}, lambda q: 2
    ),
    "AROON": _IndicatorSpec(
        ("high", "low"),
        ("aroon_down", "aroon_up"),
        {"timeperiod": 14},
        _TP,
        lambda q: q["timeperiod"] + 1,
    ),
    # Directional movement family
    "ADX": _IndicatorSpec(
        _HLC, ("adx",), {"timeperiod": 14}, _TP, lambda q: 2 * q["timeperiod"] + 1
    ),
    "ADXR": _IndicatorSpec(
        _HLC, ("adxr",), {"timeperiod": 14}, _TP, lambda q: 3 * q["timeperiod"] + 1
    ),
    "PLUS_DI": _IndicatorSpec(
        _HLC, ("plus_di",), {"timeperiod": 14}, _TP, lambda q: q["timeperiod"] + 1
    ),
    "MINUS_DI": _IndicatorSpec(
        _HLC, ("minus_di",), {"timeperiod": 14}, _TP, lambda q: q["timeperiod"] + 1
    ),
    # Other
    "ULTOSC": _IndicatorSpec(
        _HLC,
        ("ultosc",),
        {"timeperiod1": 7, "timeperiod2": 14, "timeperiod3": 28},
        {},
        lambda q: q["timeperiod3"] + 2,
    ),
}

# Tool parameters that map to TA-Lib float kwargs (everything else is int-coerced).
_FLOAT_PARAMS = {"matype", "nbdevup", "nbdevdn"}


# ---------------------------------------------------------------------------
# MCP tools
# ---------------------------------------------------------------------------


async def technical_indicator_info(group: str | None = None) -> dict[str, Any]:
    """Catalog of TA-Lib functions and bawan's curated compute subset (Phase 1a 指標引擎).

    Driven by ``talib.get_function_groups()``: returns every TA-Lib group and function,
    marks which functions :func:`technical_compute_indicator` can compute (with required
    inputs, outputs, default parameters and minimum-bar warmup), and states the unified
    ddof policy. Pass ``group`` (e.g. "Momentum Indicators") to filter to one group.

    Note: BIAS (乖離率, CN-style) has no TA-Lib function and is not curated; MTM is
    covered by TA-Lib's ``MOM``.
    """
    try:
        import talib

        groups: dict[str, list[str]] = talib.get_function_groups()
        if group is not None:
            matches = [g for g in groups if g.lower() == group.strip().lower()]
            if not matches:
                raise ValueError(f"unknown group '{group}'; available: {sorted(groups)}")
            groups = {matches[0]: groups[matches[0]]}

        functions: dict[str, Any] = {}
        for g, fns in sorted(groups.items()):
            for fn in sorted(fns):
                spec = _SPECS.get(fn)
                if spec is None:
                    functions[fn] = {"group": g, "curated": False}
                else:
                    functions[fn] = {
                        "group": g,
                        "curated": True,
                        "inputs": list(spec.inputs),
                        "outputs": list(spec.outputs),
                        "defaults": dict(spec.defaults),
                        "min_bars": spec.warmup(dict(spec.defaults)),
                    }
        return {
            "status": "success",
            "talib_version": talib.__version__,
            "ddof_policy": _DDOF_POLICY,
            "curated_count": len(_SPECS),
            "groups": {g: sorted(fns) for g, fns in sorted(groups.items())},
            "functions": functions,
        }
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


async def technical_compute_indicator(
    ticker: str,
    indicator: str,
    days: int | None = None,
    period: int | None = None,
    fastperiod: int | None = None,
    slowperiod: int | None = None,
    signalperiod: int | None = None,
    matype: int | None = None,
    nbdevup: float | None = None,
    nbdevdn: float | None = None,
) -> dict[str, Any]:
    """Compute a curated TA-Lib indicator over a ticker's OHLCV history (Phase 1a).

    ``indicator`` is a TA-Lib function name (case-insensitive), e.g. "RSI", "BBANDS",
    "STOCH", "MACD-family APO/PPO", "OBV", "ATR". Call ``technical_indicator_info``
    for the full curated list with inputs/outputs/defaults. Only parameters applicable
    to the chosen function are accepted (e.g. ``period`` for single-period functions,
    ``fastperiod``/``slowperiod`` for APO/PPO/ADOSC, ``nbdevup``/``nbdevdn`` for
    BBANDS); passing an inapplicable parameter is an error.

    Output: ``series`` maps each output name to a float list aligned with ``dates``
    (same length as the fetched history; leading warmup positions are null), plus
    ``first_valid`` per output. History fetch floors at 400 calendar days so warmup
    is satisfied; insufficient history, empty fetches and non-finite prices are errors.

    ddof policy: population standard deviation (ddof=0), matching TA-Lib's native
    BBANDS/STDDEV. The legacy frame tool's bollinger uses sample stdev ddof=1; the two
    relate by sigma_sample = sigma_population * sqrt(n/(n-1)). See the module docstring
    and tests/technical/fixtures/parity_golden.json for the aligned parity fixtures.
    """
    try:
        import talib

        overrides = {
            "period": period,
            "fastperiod": fastperiod,
            "slowperiod": slowperiod,
            "signalperiod": signalperiod,
            "matype": matype,
            "nbdevup": nbdevup,
            "nbdevdn": nbdevdn,
        }
        given = {name: value for name, value in overrides.items() if value is not None}

        key = indicator.strip().upper()
        spec = _SPECS.get(key)
        if spec is None:
            raise ValueError(
                f"unknown indicator '{indicator}'; call technical_indicator_info "
                f"for the curated list ({len(_SPECS)} functions)"
            )
        for name in given:
            if name not in spec.param_map:
                raise ValueError(
                    f"parameter '{name}' is not applicable to indicator '{key}' "
                    f"(applicable: {sorted(spec.param_map) or 'none'})"
                )
        if days is not None and days < 1:
            raise ValueError("'days' must be >= 1")
        for name, value in given.items():
            if name in _FLOAT_PARAMS:
                continue
            if int(value) < 1:
                raise ValueError(f"parameter '{name}' must be >= 1")
        if given.get("matype") is not None and not 0 <= int(given["matype"]) <= 4:
            raise ValueError("'matype' must be 0..4")
        for name in ("nbdevup", "nbdevdn"):
            if given.get(name) is not None and float(given[name]) <= 0:
                raise ValueError(f"parameter '{name}' must be > 0")

        effective = dict(spec.defaults)
        for name, value in given.items():
            kwarg = spec.param_map[name]
            effective[kwarg] = float(value) if name in _FLOAT_PARAMS else int(value)

        settings = get_technical_settings()
        requested = days if days is not None else settings.default_days
        calendar_days = max(requested, _MIN_HISTORY_CALENDAR_DAYS)
        end = date.today()
        start = end - timedelta(days=calendar_days)
        df = await _require_source().get_price_history(ticker, start, end)
        if df is None or df.empty:
            raise ValueError(f"no price history for ticker '{ticker}'")

        columns = {"close": "Close", "high": "High", "low": "Low", "volume": "Volume"}
        arrays: dict[str, np.ndarray] = {}
        for role in spec.inputs:
            col = columns[role]
            if col not in df.columns:
                if role.lower() in df.columns:
                    col = role.lower()
                else:
                    raise ValueError(f"price frame for '{ticker}' is missing column '{col}'")
            arr = np.asarray(df[col], dtype=float)
            if not np.isfinite(arr).all():
                raise ValueError(f"non-finite values in '{col}' for ticker '{ticker}'")
            arrays[role] = arr

        need = spec.warmup(effective)
        if len(df) < need:
            raise ValueError(
                f"insufficient history for {key}: needs at least {need} bars, got {len(df)} "
                f"(requested {requested} days, floor {_MIN_HISTORY_CALENDAR_DAYS} calendar days)"
            )

        fn = getattr(talib, key)
        raw = fn(*[arrays[role] for role in spec.inputs], **effective)
        outputs = list(raw) if isinstance(raw, tuple) else [raw]
        if len(outputs) != len(spec.outputs):
            raise ValueError(
                f"TA-Lib {key} returned {len(outputs)} outputs, expected {len(spec.outputs)}"
            )

        dates = [d.date().isoformat() if hasattr(d, "date") else str(d) for d in df.index]
        series: dict[str, list[float | None]] = {}
        first_valid: dict[str, str | None] = {}
        for name, arr in zip(spec.outputs, outputs, strict=True):
            arr = np.asarray(arr, dtype=float)
            series[name] = [None if np.isnan(v) else float(v) for v in arr]
            first = next((i for i, v in enumerate(arr) if not np.isnan(v)), None)
            first_valid[name] = dates[first] if first is not None else None
        return {
            "status": "success",
            "ticker": ticker,
            "indicator": key,
            "params": effective,
            "bar_count": len(df),
            "dates": dates,
            "series": series,
            "first_valid": first_valid,
        }
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


# Registration tuple (defined after the tool functions above).
_TOOLS = (technical_indicator_info, technical_compute_indicator)


def register(mcp: "ToolRegistrar") -> None:
    """Register the TA-Lib indicator engine tools on ``mcp``."""
    for fn in _TOOLS:
        mcp.tool(name=fn.__name__, annotations=_READ_ONLY_ANNOTATIONS)(fn)
