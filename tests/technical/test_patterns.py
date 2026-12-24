"""patterns.detect 单元测试：合成 K 線構造每个 v1 型態的 positive/negative case。

純函數測試：無 service/client/mock（Review Focus #6）。df 栏位 open/high/low/
close/volume（小寫），DatetimeIndex。
"""

import pandas as pd
import pytest

from bawan.technical.patterns import THRESHOLDS, detect


def _df(candles: list[tuple[float, float, float, float]]) -> pd.DataFrame:
    """candles: [(open, high, low, close), ...] → 营业日 DatetimeIndex frame。"""
    idx = pd.bdate_range("2026-01-01", periods=len(candles))
    return pd.DataFrame(
        {
            "open": [c[0] for c in candles],
            "high": [c[1] for c in candles],
            "low": [c[2] for c in candles],
            "close": [c[3] for c in candles],
            "volume": [1000.0] * len(candles),
        },
        index=idx,
    )


def _names(detections: list[dict]) -> list[str]:
    return [d["pattern"] for d in detections]


# --- doji ----------------------------------------------------------------------


def test_doji_positive():
    # body 0.5 / range 10 = 0.05 ≤ 0.10
    df = _df([(100.0, 105.0, 95.0, 100.5)])
    got = detect(df, patterns=["doji"])
    assert len(got) == 1
    assert got[0]["pattern"] == "doji"
    assert got[0]["direction"] == "neutral"


def test_doji_negative():
    # body 3 / range 10 = 0.30 > 0.10
    df = _df([(100.0, 105.0, 95.0, 103.0)])
    assert detect(df, patterns=["doji"]) == []


# --- hammer / hanging man / shooting star --------------------------------------


def test_hammer_positive():
    # 下影 5 ≥ 2×实体 2；上影 0.5 ≤ 实体；預設趋势未定→hammer（bullish）
    df = _df([(100.0, 102.5, 95.0, 102.0)])
    got = detect(df, patterns=["hammer"])
    assert len(got) == 1
    assert got[0]["direction"] == "bullish"


def test_hanging_man_positive_after_uptrend():
    # 前 6 根上升 → 同錘形標 hanging man（bearish）
    candles = [(100 + i, 101 + i, 99 + i, 100.5 + i) for i in range(6)]
    candles.append((115.0, 117.5, 110.0, 117.0))  # 实体 2、下影 5、上影 0.5
    df = _df(candles)
    got = detect(df, patterns=["hanging_man"])
    assert len(got) == 1
    assert got[0]["direction"] == "bearish"


def test_shooting_star_positive_after_uptrend():
    candles = [(100 + i, 101 + i, 99 + i, 100.5 + i) for i in range(6)]
    candles.append((117.0, 122.0, 114.5, 115.0))  # 实体 2、上影 5 ≥ 2×、下影 0.5
    df = _df(candles)
    got = detect(df, patterns=["shooting_star"])
    assert len(got) == 1
    assert got[0]["direction"] == "bearish"


def test_hammer_rejects_thin_body():
    # body/range = 0.019 ≤ 0.10 → 被 doji 吃掉；hammer 要求非 doji 实体
    df = _df([(100.0, 100.2, 95.0, 100.1)])
    assert detect(df, patterns=["hammer"]) == []


# --- marubozu ------------------------------------------------------------------


def test_marubozu_positive():
    # body 4 / range 4.2 ≈ 0.952 ≥ 0.95
    df = _df([(100.0, 104.1, 99.9, 104.0)])
    got = detect(df, patterns=["marubozu"])
    assert len(got) == 1
    assert got[0]["direction"] == "bullish"


def test_marubozu_negative_with_shadow():
    # body 4 / range 6 ≈ 0.667 < 0.95
    df = _df([(100.0, 105.0, 98.0, 104.0)])
    assert detect(df, patterns=["marubozu"]) == []


# --- engulfing ------------------------------------------------------------------


def test_bullish_engulfing_positive():
    df = _df([(105.0, 106.0, 99.0, 100.0), (99.0, 107.0, 98.0, 106.0)])
    got = detect(df, patterns=["bullish_engulfing"])
    assert len(got) == 1
    assert got[0]["direction"] == "bullish"


def test_bullish_engulfing_negative_same_color():
    # 前根也是紅色 → 非 engulfing
    df = _df([(100.0, 106.0, 99.0, 105.0), (99.0, 107.0, 98.0, 106.0)])
    assert detect(df, patterns=["bullish_engulfing"]) == []


def test_bearish_engulfing_positive():
    df = _df([(99.0, 106.0, 98.0, 105.0), (106.0, 107.0, 97.0, 99.0)])
    got = detect(df, patterns=["bearish_engulfing"])
    assert len(got) == 1
    assert got[0]["direction"] == "bearish"


# --- harami ---------------------------------------------------------------------


def test_bullish_harami_positive():
    # 前根大陰、後根小紅实体完全包含於前根实体内（bullish 反轉）
    df = _df([(109.0, 110.0, 99.0, 100.0), (103.0, 104.0, 102.5, 103.5)])
    got = detect(df, patterns=["bullish_harami"])
    assert len(got) == 1
    assert got[0]["direction"] == "bullish"


def test_bearish_harami_positive():
    df = _df([(99.0, 110.0, 98.0, 109.0), (105.5, 106.0, 104.0, 105.0)])
    got = detect(df, patterns=["bearish_harami"])
    assert len(got) == 1
    assert got[0]["direction"] == "bearish"


# --- morning / evening star ------------------------------------------------------


def test_morning_star_positive():
    candles = [
        (110.0, 111.0, 99.0, 100.0),  # 大陰
        (98.0, 98.8, 97.0, 97.5),  # 小实体星（跳空低開）
        (98.5, 107.0, 98.0, 106.0),  # 大紅、收在前根实体中点（105）之上
    ]
    got = detect(_df(candles), patterns=["morning_star"])
    assert len(got) == 1
    assert got[0]["direction"] == "bullish"


def test_evening_star_positive():
    candles = [
        (99.0, 110.0, 98.0, 109.0),  # 大紅
        (111.0, 112.2, 110.8, 111.4),  # 小实体星（跳空高開）
        (111.0, 111.5, 102.0, 103.0),  # 大陰、收在前根实体中点（104）之下
    ]
    got = detect(_df(candles), patterns=["evening_star"])
    assert len(got) == 1
    assert got[0]["direction"] == "bearish"


def test_morning_star_negative_no_third_confirmation():
    candles = [
        (110.0, 111.0, 99.0, 100.0),
        (98.0, 98.8, 97.0, 97.5),
        (98.5, 100.0, 98.0, 99.5),  # 第三根未收过中点
    ]
    assert detect(_df(candles), patterns=["morning_star"]) == []


# --- three soldiers / crows ------------------------------------------------------


def test_three_white_soldiers_positive():
    candles = [
        (100.0, 106.0, 99.5, 105.0),
        (104.0, 110.0, 103.5, 109.0),
        (108.0, 114.0, 107.5, 113.0),
    ]
    got = detect(_df(candles), patterns=["three_white_soldiers"])
    assert len(got) == 1
    assert got[0]["direction"] == "bullish"


def test_three_black_crows_positive():
    candles = [
        (113.0, 113.5, 107.0, 108.0),
        (109.0, 109.5, 103.0, 104.0),
        (105.0, 105.5, 99.0, 100.0),
    ]
    got = detect(_df(candles), patterns=["three_black_crows"])
    assert len(got) == 1
    assert got[0]["direction"] == "bearish"


def test_three_white_soldiers_negative_one_red():
    candles = [
        (100.0, 106.0, 99.5, 105.0),
        (104.0, 110.0, 103.5, 109.0),
        (108.0, 109.0, 102.0, 103.0),  # 紅色
    ]
    assert detect(_df(candles), patterns=["three_white_soldiers"]) == []


# --- gap --------------------------------------------------------------------------


def test_gap_up_positive():
    df = _df([(100.0, 101.0, 99.0, 100.0), (102.0, 103.0, 101.5, 102.5)])
    got = detect(df, patterns=["gap"])
    assert len(got) == 1
    assert got[0]["direction"] == "bullish"
    assert "gap" in got[0]["note"]


def test_gap_down_positive():
    df = _df([(100.0, 101.0, 99.0, 100.0), (98.0, 98.5, 97.0, 97.5)])
    got = detect(df, patterns=["gap"])
    assert len(got) == 1
    assert got[0]["direction"] == "bearish"


def test_gap_negative_small_open_diff():
    # +0.5% < 1% 阈值 → 不算 gap
    df = _df([(100.0, 101.0, 99.0, 100.0), (100.5, 101.0, 99.5, 100.8)])
    assert detect(df, patterns=["gap"]) == []


# --- 契约行为 -----------------------------------------------------------------------


def test_empty_df_returns_empty_list():
    df = _df([])
    assert detect(df) == []


def test_default_patterns_runs_all():
    df = _df([(100.0, 105.0, 95.0, 100.5)])
    got = detect(df)
    assert any(d["pattern"] == "doji" for d in got)


def test_pattern_subset_filter():
    df = _df([(100.0, 105.0, 95.0, 100.5)])
    got = detect(df, patterns=["doji", "marubozu"])
    assert _names(got) == ["doji"]


def test_unknown_pattern_raises():
    df = _df([(100.0, 105.0, 95.0, 100.5)])
    with pytest.raises(ValueError):
        detect(df, patterns=["no_such_pattern"])


def test_results_sorted_by_date():
    candles = [
        (100.0, 105.0, 95.0, 100.5),  # doji @ day1
        (105.0, 106.0, 99.0, 100.0),  # 前根陰
        (99.0, 107.0, 98.0, 106.0),  # engulfing @ day3
        (100.0, 104.1, 99.9, 104.0),  # marubozu @ day4
    ]
    got = detect(_df(candles))
    dates = [d["date"] for d in got]
    assert dates == sorted(dates)
    assert len(got) >= 3


def test_thresholds_constants():
    assert THRESHOLDS["doji_body_range_max"] == 0.10
    assert THRESHOLDS["hammer_shadow_ratio"] == 2.0
    assert THRESHOLDS["marubozu_body_range_min"] == 0.95
