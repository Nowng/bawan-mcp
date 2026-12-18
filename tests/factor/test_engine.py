"""§3A factor engine 測試（純計算、手算 golden、無 IO）。

契約錨點（plan §3A、spec bawan.taalgo.factor-toolkit）：
- forward_returns = close.shift(-h)/close − 1，最後 h 日 NaN。
- information_coefficient：逐日 Spearman；ic_mean/ic_std(ddof=1)/icir=mean/std/
  t_stat=mean/(std/√n)/coverage；ic_std==0 → icir 與 t_stat 為 None。
- quantile_returns：逐日 rank-based 分桶（ties 安全）；spread=top−bottom 均值。
- factor_decay：各 horizon 的 ic_mean/icir。
- rank_autocorrelation：相鄰 periods 期 rank 相關均值；turnover=1−autocorr 由 service 層算。
- 驗證：horizon≤0 / n_quantiles<2 / periods≤0 / 空面板 / 形貌不符 → ValueError。
"""

import numpy as np
import pandas as pd
import pytest

from bawan.factor.engine import (
    factor_decay,
    forward_returns,
    information_coefficient,
    quantile_returns,
    rank_autocorrelation,
)

DATES = pd.DatetimeIndex(["2024-01-02", "2024-01-03", "2024-01-04"], name="date")
TICKERS = ["A", "B", "C"]


def _panel(values: list[list[float]], dates=DATES, tickers=TICKERS) -> pd.DataFrame:
    return pd.DataFrame(values, index=dates, columns=tickers)


# --- forward_returns ---------------------------------------------------------


def test_forward_returns_simple_horizon_1():
    close = pd.DataFrame(
        {"X": [100.0, 110.0, 121.0, 133.1]},
        index=pd.DatetimeIndex(
            ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"], name="date"
        ),
    )
    fwd = forward_returns(close, 1)
    assert fwd["X"].iloc[:3].tolist() == pytest.approx([0.1, 0.1, 0.1])
    assert np.isnan(fwd["X"].iloc[3])  # 最後一日無前視報酬


def test_forward_returns_horizon_2_drops_last_two():
    close = pd.DataFrame(
        {"X": [100.0, 110.0, 121.0, 133.1]},
        index=pd.DatetimeIndex(
            ["2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"], name="date"
        ),
    )
    fwd = forward_returns(close, 2)
    assert fwd["X"].iloc[0] == pytest.approx(0.21)  # 121/100 − 1
    assert fwd["X"].iloc[1] == pytest.approx(0.21)  # 133.1/110 − 1
    assert np.isnan(fwd["X"].iloc[2]) and np.isnan(fwd["X"].iloc[3])


def test_forward_returns_invalid_horizon():
    close = pd.DataFrame({"X": [1.0]}, index=DATES[:1])
    with pytest.raises(ValueError, match="horizon"):
        forward_returns(close, 0)


# --- information_coefficient -------------------------------------------------
# 手算：3 日 × 3 ticker。
# d1 factor=[3,1,2] fwd=[.03,.01,.02] → ranks 同向 → rho=+1
# d2 factor=[1,2,3] fwd=[.03,.01,.02] → d=(-2,1,1) Σd²=6 → rho=1−36/24=−0.5
# d3 factor=[2,3,1] fwd=[.01,.02,.03] → d=(1,1,−2) Σd²=6 → rho=−0.5
# ic=[1,−0.5,−0.5]：mean=0、std(ddof=1)=√0.75≈0.8660254、icir=0、t=0、coverage=1


def test_information_coefficient_hand_computed():
    factor = _panel([[3, 1, 2], [1, 2, 3], [2, 3, 1]])
    fwd = _panel([[0.03, 0.01, 0.02], [0.03, 0.01, 0.02], [0.01, 0.02, 0.03]])
    result = information_coefficient(factor, fwd)
    assert [point["ic"] for point in result["series"]] == pytest.approx([1.0, -0.5, -0.5])
    assert result["ic_mean"] == pytest.approx(0.0)
    assert result["ic_std"] == pytest.approx(0.8660254, abs=1e-6)
    assert result["icir"] == pytest.approx(0.0)
    assert result["t_stat"] == pytest.approx(0.0)
    assert result["coverage"] == pytest.approx(1.0)
    assert len(result["series"]) == 3


def test_information_coefficient_zero_std_gives_none_icir():
    # 2 ticker 逐日 Spearman 恆為 ±1；构造全 +1 → std=0 → icir/t_stat=None
    factor = _panel([[1, 2], [1, 2]], dates=DATES[:2], tickers=["A", "B"])
    fwd = _panel([[0.01, 0.02], [0.03, 0.04]], dates=DATES[:2], tickers=["A", "B"])
    result = information_coefficient(factor, fwd)
    assert result["ic_mean"] == pytest.approx(1.0)
    assert result["icir"] is None
    assert result["t_stat"] is None


def test_information_coefficient_pairwise_nan_skipped():
    # d2 的 A、B 因子 NaN → d2 僅 C 一筆有效 → 有效觀察 <2 → 該日跳過、coverage=2/3
    factor = _panel([[3, 1, 2], [np.nan, np.nan, 3], [2, 3, 1]])
    fwd = _panel([[0.03, 0.01, 0.02], [0.03, 0.01, 0.02], [0.01, 0.02, 0.03]])
    result = information_coefficient(factor, fwd)
    assert len(result["series"]) == 2
    assert result["coverage"] == pytest.approx(2 / 3)


def test_information_coefficient_shape_mismatch():
    factor = _panel([[1, 2], [1, 2]], dates=DATES[:2], tickers=["A", "B"])
    fwd = _panel([[0.01, 0.02]], dates=DATES[:1], tickers=["A", "B"])
    with pytest.raises(ValueError, match="same shape"):
        information_coefficient(factor, fwd)


def test_information_coefficient_empty_panel():
    factor = _panel([], dates=DATES[:0])
    fwd = _panel([], dates=DATES[:0])
    with pytest.raises(ValueError, match="empty"):
        information_coefficient(factor, fwd)


# --- quantile_returns --------------------------------------------------------
# 2 ticker 2 日、n_quantiles=2：
# d1 factor A=1,B=2 → bottom=A(fwd .01)、top=B(fwd .02)
# d2 factor A=2,B=1 → bottom=B(fwd .01)、top=A(fwd .03)
# q1 mean=(.01+.01)/2=.01、q2 mean=(.02+.03)/2=.025、spread=.015、days=2


def test_quantile_returns_hand_computed():
    factor = _panel([[1, 2], [2, 1]], dates=DATES[:2], tickers=["A", "B"])
    fwd = _panel([[0.01, 0.02], [0.03, 0.01]], dates=DATES[:2], tickers=["A", "B"])
    result = quantile_returns(factor, fwd, n_quantiles=2)
    means = [row["mean_return"] for row in result["quantile_returns"]]
    assert means == pytest.approx([0.01, 0.025])
    assert result["spread"] == pytest.approx(0.015)
    assert result["days"] == 2


def test_quantile_returns_invalid_n():
    factor = _panel([[1, 2]], dates=DATES[:1], tickers=["A", "B"])
    fwd = _panel([[0.01, 0.02]], dates=DATES[:1], tickers=["A", "B"])
    with pytest.raises(ValueError, match="n_quantiles"):
        quantile_returns(factor, fwd, n_quantiles=1)


# --- factor_decay ------------------------------------------------------------


def test_factor_decay_matches_per_horizon_ic():
    rng = np.random.default_rng(3)
    close = pd.DataFrame(
        100.0 * np.cumprod(1 + rng.normal(0, 0.01, (30, 3)), axis=0),
        index=pd.bdate_range("2024-01-02", periods=30, name="date"),
        columns=TICKERS,
    )
    factor = pd.DataFrame(rng.normal(size=(30, 3)), index=close.index, columns=TICKERS)
    decay = factor_decay(factor, close, horizons=[1, 5])
    assert [row["horizon"] for row in decay] == [1, 5]
    for row in decay:
        fwd = forward_returns(close, row["horizon"])
        direct = information_coefficient(factor, fwd)
        assert row["ic_mean"] == pytest.approx(direct["ic_mean"], nan_ok=True)


def test_factor_decay_invalid_horizon():
    close = pd.DataFrame({"A": [1.0]}, index=DATES[:1])
    factor = _panel([[1.0]], dates=DATES[:1], tickers=["A"])
    with pytest.raises(ValueError, match="horizon"):
        factor_decay(factor, close, horizons=[0])


# --- rank_autocorrelation ----------------------------------------------------
# d1=[1,2,3]、d2=[2,3,1]、d3=[3,1,2]；periods=1：
# d1↔d2 rho=−0.5、d2↔d3 rho=−0.5 → mean=−0.5


def test_rank_autocorrelation_hand_computed():
    factor = _panel([[1, 2, 3], [2, 3, 1], [3, 1, 2]])
    assert rank_autocorrelation(factor, periods=1) == pytest.approx(-0.5)


def test_rank_autocorrelation_invalid_periods():
    factor = _panel([[1, 2, 3], [2, 3, 1], [3, 1, 2]])
    with pytest.raises(ValueError, match="periods"):
        rank_autocorrelation(factor, periods=0)
