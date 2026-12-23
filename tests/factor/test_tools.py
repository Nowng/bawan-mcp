"""§3A factor tools 測試：註冊、configure seam、error payload、三支工具 happy path。"""

import numpy as np
import pandas as pd
import pytest

from bawan.factor import tools
from bawan.factor.service import FactorService


def _price_frame(periods: int = 30, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2024-01-02", periods=periods)
    close = 100.0 * np.cumprod(1 + rng.normal(0, 0.01, periods))
    return pd.DataFrame({"Close": close}, index=idx)


class _FakeAdapter:
    def __init__(self, frames):
        self._frames = frames

    async def get_price_history(self, symbol, start, end):
        frame = self._frames.get(symbol)
        return frame.copy() if frame is not None else pd.DataFrame()


class _FakeRegistrar:
    def __init__(self):
        self.tool_names: list[str] = []
        self.resources: list[str] = []

    def tool(self, name=None, annotations=None, **kwargs):
        def deco(fn):
            self.tool_names.append(name or fn.__name__)
            return fn

        return deco

    def resource(self, uri):
        def deco(fn):
            self.resources.append(uri)
            return fn

        return deco


def _records():
    dates = pd.bdate_range("2024-01-02", periods=20)
    rng = np.random.default_rng(7)
    return [
        {"ticker": t, "date": d.strftime("%Y-%m-%d"), "value": v}
        for t, vals in {"2330": rng.normal(size=20), "2454": rng.normal(size=20)}.items()
        for d, v in zip(dates, vals, strict=True)
    ]


@pytest.fixture(autouse=True)
def _reset_service():
    yield
    tools._service = None


# --- 註冊 ---------------------------------------------------------------------


def test_register_registers_three_readonly_tools():
    registrar = _FakeRegistrar()
    tools.register(registrar)
    assert sorted(registrar.tool_names) == [
        "factor_ic",
        "factor_quantile_returns",
        "factor_turnover",
    ]
    assert registrar.resources == []


# --- configure seam -----------------------------------------------------------


async def test_tools_without_configure_return_error():
    tools._service = None
    result = await tools.factor_ic(_records())
    assert result["status"] == "error"
    assert "configure" in result["error"]


# --- happy paths --------------------------------------------------------------


async def test_factor_ic_success():
    tools.configure(
        FactorService(
            market_data=_FakeAdapter({"2330": _price_frame(seed=1), "2454": _price_frame(seed=2)})
        )
    )
    result = await tools.factor_ic(_records(), horizon=5)
    assert result["status"] == "success"
    assert result["ic_mean"] is not None
    assert result["skipped_tickers"] == []


async def test_factor_quantile_returns_success():
    tools.configure(
        FactorService(
            market_data=_FakeAdapter({"2330": _price_frame(seed=1), "2454": _price_frame(seed=2)})
        )
    )
    result = await tools.factor_quantile_returns(_records(), horizon=5, n_quantiles=2)
    assert result["status"] == "success"
    assert len(result["quantile_returns"]) == 2


async def test_factor_turnover_success():
    tools.configure(FactorService(market_data=_FakeAdapter({})))
    result = await tools.factor_turnover(_records(), periods=1)
    assert result["status"] == "success"
    assert result["rank_autocorrelation"] is not None
    assert result["turnover"] == pytest.approx(1.0 - result["rank_autocorrelation"])


# --- error paths --------------------------------------------------------------


async def test_factor_ic_bad_records_returns_error():
    tools.configure(FactorService(market_data=_FakeAdapter({})))
    result = await tools.factor_ic([])
    assert result["status"] == "error"
    assert "non-empty" in result["error"]


async def test_factor_ic_invalid_horizon_returns_error():
    tools.configure(FactorService(market_data=_FakeAdapter({"2330": _price_frame()})))
    result = await tools.factor_ic(_records(), horizon=0)
    assert result["status"] == "error"
    assert "horizon" in result["error"]
