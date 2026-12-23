"""§3A FactorService 測試：fake market_data seam、驗證、skipped tickers、cell cap。"""

import numpy as np
import pandas as pd
import pytest

from bawan.factor.service import MAX_FACTOR_CELLS, FactorService


def _price_frame(periods: int = 30, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2024-01-02", periods=periods)
    close = 100.0 * np.cumprod(1 + rng.normal(0, 0.01, periods))
    return pd.DataFrame(
        {"Open": close, "High": close, "Low": close, "Close": close, "Volume": 1000},
        index=idx,
    )


class _FakeAdapter:
    """PriceHistoryAdapter  seam：get_price_history(symbol, start, end) → frame。"""

    def __init__(self, frames: dict[str, pd.DataFrame]) -> None:
        self._frames = frames
        self.calls: list[tuple] = []

    async def get_price_history(self, symbol, start, end):
        self.calls.append((symbol, start, end))
        frame = self._frames.get(symbol)
        return frame.copy() if frame is not None else pd.DataFrame()


def _records(ticker_values: dict[str, list[float]], dates=None) -> list[dict]:
    if dates is None:
        dates = pd.bdate_range("2024-01-02", periods=20)
    return [
        {"ticker": t, "date": d.strftime("%Y-%m-%d"), "value": v}
        for t, vals in ticker_values.items()
        for d, v in zip(dates, vals, strict=False)
    ]


def _service() -> FactorService:
    frames = {"2330": _price_frame(seed=1), "2454": _price_frame(seed=2)}
    return FactorService(market_data=_FakeAdapter(frames))


# --- analyze_ic ---------------------------------------------------------------


async def test_analyze_ic_success():
    service = _service()
    rng = np.random.default_rng(7)
    records = _records({"2330": rng.normal(size=20).tolist(), "2454": rng.normal(size=20).tolist()})
    result = await service.analyze_ic(records, horizon=5)
    assert result["status"] == "success"
    assert result["ic_mean"] is not None
    assert result["skipped_tickers"] == []
    assert set(result["tickers"]) == {"2330", "2454"}
    assert result["window"]["start"] <= result["window"]["end"]
    assert result["horizon"] == 5
    assert len(result["series"]) > 0


async def test_unknown_ticker_skipped():
    service = _service()
    records = _records({"2330": [1.0] * 20, "9999": [2.0] * 20})
    result = await service.analyze_ic(records, horizon=5)
    assert result["status"] == "success"
    assert result["skipped_tickers"] == ["9999"]
    assert result["tickers"] == ["2330"]


async def test_all_tickers_missing_price_raises():
    service = _service()
    records = _records({"9999": [1.0] * 20})
    with pytest.raises(ValueError, match="no price"):
        await service.analyze_ic(records, horizon=5)


# --- 輸入驗證 -----------------------------------------------------------------


async def test_empty_records_raises():
    service = _service()
    with pytest.raises(ValueError, match="non-empty"):
        await service.analyze_ic([], horizon=5)


async def test_bad_value_type_raises():
    service = _service()
    records = _records({"2330": [1.0] * 20})
    records[0]["value"] = "abc"
    with pytest.raises(ValueError, match="value"):
        await service.analyze_ic(records, horizon=5)


async def test_bool_value_raises():
    service = _service()
    records = _records({"2330": [1.0] * 20})
    records[0]["value"] = True
    with pytest.raises(ValueError, match="value"):
        await service.analyze_ic(records, horizon=5)


async def test_bad_date_raises():
    service = _service()
    records = _records({"2330": [1.0] * 20})
    records[0]["date"] = "not-a-date"
    with pytest.raises(ValueError, match="date"):
        await service.analyze_ic(records, horizon=5)


async def test_missing_ticker_raises():
    service = _service()
    records = _records({"2330": [1.0] * 20})
    del records[0]["ticker"]
    with pytest.raises(ValueError, match="ticker"):
        await service.analyze_ic(records, horizon=5)


async def test_cell_cap_exceeded_raises():
    service = _service()
    dates = pd.bdate_range("2020-01-01", periods=MAX_FACTOR_CELLS + 1)
    records = [{"ticker": "2330", "date": d.strftime("%Y-%m-%d"), "value": 1.0} for d in dates]
    with pytest.raises(ValueError, match="too large"):
        await service.analyze_ic(records, horizon=5)


def test_build_panel_duplicates_keep_last():
    service = _service()
    records = [
        {"ticker": "2330", "date": "2024-01-02", "value": 1.0},
        {"ticker": "2330", "date": "2024-01-02", "value": 9.0},
        {"ticker": "2330", "date": "2024-01-03", "value": 2.0},
    ]
    panel = service._build_panel(records)
    assert panel.loc[pd.Timestamp("2024-01-02"), "2330"] == 9.0
    assert panel.shape == (2, 1)


# --- quantile / turnover ------------------------------------------------------


async def test_analyze_quantile_returns_success():
    service = _service()
    rng = np.random.default_rng(11)
    records = _records({"2330": rng.normal(size=20).tolist(), "2454": rng.normal(size=20).tolist()})
    result = await service.analyze_quantile_returns(records, horizon=5, n_quantiles=2)
    assert result["status"] == "success"
    assert len(result["quantile_returns"]) == 2
    assert result["spread"] is not None
    assert result["skipped_tickers"] == []


async def test_analyze_turnover_success():
    service = _service()
    # 兩 ticker 才有截面；單 ticker 時 rank 變異為 0 → autocorr=None（另案測）
    records = _records({"2330": [1.0, 2.0, 3.0] * 7, "2454": [3.0, 2.0, 1.0] * 7})
    result = await service.analyze_turnover(records, periods=1)
    assert result["status"] == "success"
    assert result["periods"] == 1
    autocorr = result["rank_autocorrelation"]
    assert autocorr is not None
    assert result["turnover"] == pytest.approx(1.0 - autocorr)
