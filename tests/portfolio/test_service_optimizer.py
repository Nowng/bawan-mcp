"""§2B portfolio_optimize — service 層測試（fake adapter、檔案式 sqlite、無網路）。

契約錨點（plan §2B、spec bawan.taalgo.portfolio-optimizer-reverse）：
- objective 白名單 {max_sharpe, min_volatility, efficient_risk, hrp}；非法 → ValueError。
- efficient_risk 必須附 target_volatility；缺席 → ValueError。
- 少於兩檔 → ValueError（_resolve_tickers 上游行為）。
- 單一標的無價格史 → ValueError 含該 symbol；合併後列數 < MIN_PRICES_ROWS → ValueError 含列數。
- payload：objective / weights / diagnostics / resolved_tickers / window。
"""

import numpy as np
import pandas as pd
import pytest

from bawan.platform.config import DatabaseSettings
from bawan.platform.db import create_engine_from_settings
from bawan.portfolio.config import get_portfolio_settings
from bawan.portfolio.service import PortfolioService


def _prices(n: int = 250) -> pd.DataFrame:
    rng = np.random.default_rng(7)
    idx = pd.bdate_range("2024-01-02", periods=n)
    cols = {"AAAA": 0.001, "BBBB": 0.0015, "CCCC": 0.0005}
    data = {s: 100.0 * np.cumprod(1.0 + rng.normal(mu, 0.015, n)) for s, mu in cols.items()}
    return pd.DataFrame(data, index=idx)


class _FakeAdapter:
    """PortfolioMarketDataSource fake：回傳預設 frame；未知 symbol → 空 frame。"""

    def __init__(self, frames: dict[str, pd.DataFrame]):
        self._frames = frames

    async def get_price_history(self, symbol, start, end):
        frame = self._frames.get(symbol)
        return pd.DataFrame() if frame is None else frame


def _frames() -> dict[str, pd.DataFrame]:
    """完整 OHLCV frame（service 只讀 Close，但餵好满契約欄位）。"""
    p = _prices()
    out: dict[str, pd.DataFrame] = {}
    for s in p.columns:
        close = p[s]
        out[s] = pd.DataFrame(
            {
                "Open": close,
                "High": close * 1.01,
                "Low": close * 0.99,
                "Close": close,
                "Volume": 1000,
            },
            index=close.index,
        )
    return out


def _service(tmp_path, frames: dict[str, pd.DataFrame]) -> PortfolioService:
    engine = create_engine_from_settings(
        DatabaseSettings(url=f"sqlite:///{tmp_path}/portfolio.db", use_pooling=True)
    )
    return PortfolioService(
        engine,
        market_data=_FakeAdapter(frames),  # ty: ignore[invalid-argument-type]  # duck-typed stub
        settings=get_portfolio_settings(),
    )


async def test_optimize_portfolio_success_payload(tmp_path):
    svc = _service(tmp_path, _frames())
    result = await svc.optimize_portfolio(tickers=["AAAA", "BBBB", "CCCC"])
    assert result["objective"] == "max_sharpe"
    assert sum(result["weights"].values()) == pytest.approx(1.0, abs=1e-6)
    assert set(result["diagnostics"]) == {"expected_return", "volatility", "sharpe_ratio"}
    assert result["resolved_tickers"] == ["AAAA", "BBBB", "CCCC"]
    assert result["window"] == {"start": None, "end": None}


async def test_optimize_portfolio_hrp_objective(tmp_path):
    svc = _service(tmp_path, _frames())
    result = await svc.optimize_portfolio(tickers=["AAAA", "BBBB", "CCCC"], objective="hrp")
    assert result["objective"] == "hrp"
    assert sum(result["weights"].values()) == pytest.approx(1.0, abs=1e-6)


async def test_optimize_portfolio_invalid_objective_raises(tmp_path):
    svc = _service(tmp_path, _frames())
    with pytest.raises(ValueError, match="objective"):
        await svc.optimize_portfolio(tickers=["AAAA", "BBBB"], objective="magic")


async def test_optimize_portfolio_efficient_risk_requires_target(tmp_path):
    svc = _service(tmp_path, _frames())
    with pytest.raises(ValueError, match="target_volatility"):
        await svc.optimize_portfolio(tickers=["AAAA", "BBBB", "CCCC"], objective="efficient_risk")


async def test_optimize_portfolio_single_ticker_raises(tmp_path):
    svc = _service(tmp_path, _frames())
    with pytest.raises(ValueError):
        await svc.optimize_portfolio(tickers=["AAAA"])


async def test_optimize_portfolio_missing_history_raises(tmp_path):
    frames = _frames()
    del frames["CCCC"]  # adapter 對 CCCC 回空 frame
    svc = _service(tmp_path, frames)
    with pytest.raises(ValueError, match="CCCC"):
        await svc.optimize_portfolio(tickers=["AAAA", "BBBB", "CCCC"])


async def test_optimize_portfolio_too_few_rows_raises(tmp_path):
    frames = {s: f.head(10) for s, f in _frames().items()}
    svc = _service(tmp_path, frames)
    with pytest.raises(ValueError, match="rows"):
        await svc.optimize_portfolio(tickers=["AAAA", "BBBB", "CCCC"])


async def test_optimize_portfolio_normalizes_tickers(tmp_path):
    svc = _service(tmp_path, _frames())
    result = await svc.optimize_portfolio(tickers=["aaaa", "Bbbb", " cccc "])
    assert result["resolved_tickers"] == ["AAAA", "BBBB", "CCCC"]


async def test_optimize_portfolio_window_dates_echoed(tmp_path):
    svc = _service(tmp_path, _frames())
    result = await svc.optimize_portfolio(
        tickers=["AAAA", "BBBB", "CCCC"],
        start_date="2024-06-03",
        end_date="2024-12-31",
    )
    assert result["window"] == {"start": "2024-06-03", "end": "2024-12-31"}
