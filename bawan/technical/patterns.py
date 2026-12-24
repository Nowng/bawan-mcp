"""K 線型態偵測（patterns）— 純 pandas/numpy 規則、零 TA-Lib 依賴。

Roadmap P1 Task 2（`docs/superpowers/plans/2026-12-24-p1-roadmap.md`；裁示 3：
价格 seam 走 PriceHistoryAdapter 還原權息 adjusted bars，本模組只吃 DataFrame）。

輸入 df 栏位：open/high/low/close/volume（小寫）＋DatetimeIndex（每列一交易日）。
輸出：按日期排序的 `[{date, pattern, direction, note}]`；direction ∈
"bullish"|"bearish"|"neutral"。未知 pattern 名 raise ValueError；空 df → 空 list。

v1 型態集（第一批，純 OHLC 規則）：
- 單根：doji、hammer、hanging_man、shooting_star、marubozu
- 双根：bullish/bearish_engulfing、bullish/bearish_harami
- 三根：morning_star、evening_star、three_white_soldiers、three_black_crows
- gap（開窗跳空標記）

錘形家族判別：hammer 几何＝下影 ≥ 2×实体、上影 ≤ 实体；若同時处于上升趨勢
（近 trend_lookback 根收盤走高）→ hanging_man（bearish）；鏡像（上影 ≥ 2×实体、
下影 ≤ 实体）＋上升趨勢 → shooting_star（bearish）；趋势未定（歷史不足）時預設
hammer（bullish）。doji 实体（body/range ≤ 阈值）優先吃掉錘形候選——錘形要求
非 doji 实体。
"""

from __future__ import annotations

from collections.abc import Callable

import pandas as pd

__all__ = ["THRESHOLDS", "detect"]

# 型態阈值（Global Constraints 落地值；builder 決定）
THRESHOLDS: dict[str, float] = {
    "doji_body_range_max": 0.10,  # doji 实体/全距 ≤ 0.10
    "hammer_shadow_ratio": 2.0,  # hammer 下影 ≥ 2×实体、上影 ≤ 实体
    "marubozu_body_range_min": 0.95,  # marubozu 实体/全距 ≥ 0.95
    "gap_pct": 0.01,  # 跳空幅度阈值 1%
    "star_body_ratio": 0.5,  # 星線实体 ≤ 前根实体 × 0.5
    "trend_lookback": 5,  # 趨勢判定回看根數
}

_REQUIRED = ("open", "high", "low", "close")


def _candle(df: pd.DataFrame, i: int) -> tuple[float, float, float, float]:
    return (
        float(df["open"].iloc[i]),
        float(df["high"].iloc[i]),
        float(df["low"].iloc[i]),
        float(df["close"].iloc[i]),
    )


def _body_range(open_: float, high: float, low: float, close: float):
    body = abs(close - open_)
    rng = high - low
    upper = high - max(open_, close)
    lower = min(open_, close) - low
    return body, rng, upper, lower


def _is_bullish(o: float, c: float) -> bool:
    return c > o


def _uptrend(df: pd.DataFrame, i: int) -> bool | None:
    """近 trend_lookback 根收盤走高 → True；走低 → False；歷史不足 → None。"""
    lookback = int(THRESHOLDS["trend_lookback"])
    if i < lookback:
        return None
    return bool(df["close"].iloc[i - 1] > df["close"].iloc[i - 1 - lookback])


# --- 單根型態 ---------------------------------------------------------------------


def _doji(df: pd.DataFrame, i: int):
    o, h, lo, c = _candle(df, i)
    body, rng, _, _ = _body_range(o, h, lo, c)
    if rng <= 0.0:
        return None
    ratio = body / rng
    if ratio <= THRESHOLDS["doji_body_range_max"]:
        return "neutral", f"doji：实体/全距 {ratio:.2f} ≤ {THRESHOLDS['doji_body_range_max']}"
    return None


def _hammer_shape(df: pd.DataFrame, i: int):
    """锤形家族回傳 (kind, note)；kind ∈ hammer/hanging_man/shooting_star。"""
    o, h, lo, c = _candle(df, i)
    body, rng, upper, lower = _body_range(o, h, lo, c)
    if rng <= 0.0 or body <= 0.0 or body / rng <= THRESHOLDS["doji_body_range_max"]:
        return None  # doji 实体或零实体 → 非錘形
    ratio = THRESHOLDS["hammer_shadow_ratio"]
    trend = _uptrend(df, i)
    if lower >= ratio * body and upper <= body:
        if trend is True:
            return "hanging_man", f"hanging man：下影 {lower:.2f} ≥ {ratio}×实体、上升趨勢中"
        return "hammer", f"hammer：下影 {lower:.2f} ≥ {ratio}×实体、上影 {upper:.2f} ≤ 实体"
    if upper >= ratio * body and lower <= body:
        if trend is True:
            return "shooting_star", f"shooting star：上影 {upper:.2f} ≥ {ratio}×实体、上升趨勢中"
        return None
    return None


def _hammer(df: pd.DataFrame, i: int):
    got = _hammer_shape(df, i)
    if got is None or got[0] != "hammer":
        return None
    return "bullish", got[1]


def _hanging_man(df: pd.DataFrame, i: int):
    got = _hammer_shape(df, i)
    if got is None or got[0] != "hanging_man":
        return None
    return "bearish", got[1]


def _shooting_star(df: pd.DataFrame, i: int):
    got = _hammer_shape(df, i)
    if got is None or got[0] != "shooting_star":
        return None
    return "bearish", got[1]


def _marubozu(df: pd.DataFrame, i: int):
    o, h, lo, c = _candle(df, i)
    body, rng, _, _ = _body_range(o, h, lo, c)
    if rng <= 0.0:
        return None
    ratio = body / rng
    if ratio >= THRESHOLDS["marubozu_body_range_min"]:
        direction = "bullish" if _is_bullish(o, c) else "bearish"
        return direction, f"marubozu：实体/全距 {ratio:.2f} ≥ {THRESHOLDS['marubozu_body_range_min']}"
    return None


# --- 双根型態 ---------------------------------------------------------------------


def _bullish_engulfing(df: pd.DataFrame, i: int):
    if i < 1:
        return None
    po, _, _, pc = _candle(df, i - 1)
    o, _, _, c = _candle(df, i)
    if not (_is_bullish(po, pc) is False and _is_bullish(o, c)):
        return None
    if o <= min(po, pc) and c >= max(po, pc):  # 前根实体被完全吞噬
        return "bullish", f"bullish engulfing：阳实体 [{o:.2f}, {c:.2f}] 吞噬前根实体"
    return None


def _bearish_engulfing(df: pd.DataFrame, i: int):
    if i < 1:
        return None
    po, _, _, pc = _candle(df, i - 1)
    o, _, _, c = _candle(df, i)
    if not (_is_bullish(po, pc) and _is_bullish(o, c) is False):
        return None
    if o >= max(po, pc) and c <= min(po, pc):
        return "bearish", f"bearish engulfing：陰实体 [{c:.2f}, {o:.2f}] 吞噬前根实体"
    return None


def _bullish_harami(df: pd.DataFrame, i: int):
    if i < 1:
        return None
    po, _, _, pc = _candle(df, i - 1)
    o, _, _, c = _candle(df, i)
    if _is_bullish(po, pc) or not _is_bullish(o, c):
        return None  # 前根需陰、後根需陽
    lo, hi = min(o, c), max(o, c)
    plo, phi = min(po, pc), max(po, pc)
    if lo >= plo and hi <= phi:  # 小实体完全包含於前根实体内
        return "bullish", f"bullish harami：小陽实体 [{lo:.2f}, {hi:.2f}] 孕於前根阴实体内"
    return None


def _bearish_harami(df: pd.DataFrame, i: int):
    if i < 1:
        return None
    po, _, _, pc = _candle(df, i - 1)
    o, _, _, c = _candle(df, i)
    if not _is_bullish(po, pc) or _is_bullish(o, c):
        return None  # 前根需陽、後根需陰
    lo, hi = min(o, c), max(o, c)
    plo, phi = min(po, pc), max(po, pc)
    if lo >= plo and hi <= phi:
        return "bearish", f"bearish harami：小陰实体 [{lo:.2f}, {hi:.2f}] 孕於前根陽实体内"
    return None


# --- 三根型態 ---------------------------------------------------------------------


def _morning_star(df: pd.DataFrame, i: int):
    if i < 2:
        return None
    o1, _, _, c1 = _candle(df, i - 2)
    o2, h2, _, c2 = _candle(df, i - 1)
    o3, _, _, c3 = _candle(df, i)
    body1 = abs(c1 - o1)
    body2 = abs(c2 - o2)
    if body1 <= 0.0 or c1 >= o1:
        return None  # 第一根需大陰
    if body2 > THRESHOLDS["star_body_ratio"] * body1:
        return None  # 星線实体需够小
    if h2 >= c1:
        return None  # 星線需跳空低開（high < 前根收盤）
    midpoint = (o1 + c1) / 2.0
    if c3 <= o3 or c3 <= midpoint:
        return None  # 第三根需大陽且收在前根实体中点之上
    return "bullish", f"morning star：第三根收 {c3:.2f} > 中点 {midpoint:.2f}"


def _evening_star(df: pd.DataFrame, i: int):
    if i < 2:
        return None
    o1, _, _, c1 = _candle(df, i - 2)
    o2, _, l2, c2 = _candle(df, i - 1)
    o3, _, _, c3 = _candle(df, i)
    body1 = abs(c1 - o1)
    body2 = abs(c2 - o2)
    if body1 <= 0.0 or c1 <= o1:
        return None  # 第一根需大陽
    if body2 > THRESHOLDS["star_body_ratio"] * body1:
        return None
    if l2 <= c1:
        return None  # 星線需跳空高開（low > 前根收盤）
    midpoint = (o1 + c1) / 2.0
    if c3 >= o3 or c3 >= midpoint:
        return None  # 第三根需大陰且收在前根实体中点之下
    return "bearish", f"evening star：第三根收 {c3:.2f} < 中点 {midpoint:.2f}"


def _three_white_soldiers(df: pd.DataFrame, i: int):
    if i < 2:
        return None
    for j in (i - 2, i - 1, i):
        o, _, _, c = _candle(df, j)
        if not _is_bullish(o, c):
            return None
    if not (
        df["open"].iloc[i - 1] > df["open"].iloc[i - 2]
        and df["open"].iloc[i] > df["open"].iloc[i - 1]
        and df["close"].iloc[i - 1] > df["close"].iloc[i - 2]
        and df["close"].iloc[i] > df["close"].iloc[i - 1]
    ):
        return None
    return "bullish", "three white soldiers：三根连续走高陽線"


def _three_black_crows(df: pd.DataFrame, i: int):
    if i < 2:
        return None
    for j in (i - 2, i - 1, i):
        o, _, _, c = _candle(df, j)
        if _is_bullish(o, c):
            return None
    if not (
        df["open"].iloc[i - 1] < df["open"].iloc[i - 2]
        and df["open"].iloc[i] < df["open"].iloc[i - 1]
        and df["close"].iloc[i - 1] < df["close"].iloc[i - 2]
        and df["close"].iloc[i] < df["close"].iloc[i - 1]
    ):
        return None
    return "bearish", "three black crows：三根连续走低陰線"


def _gap(df: pd.DataFrame, i: int):
    if i < 1:
        return None
    prev_close = float(df["close"].iloc[i - 1])
    open_ = float(df["open"].iloc[i])
    if prev_close <= 0.0:
        return None
    change = open_ / prev_close - 1.0
    threshold = THRESHOLDS["gap_pct"]
    if change >= threshold:
        return "bullish", f"gap up：開盤跳空 {change:+.2%} ≥ {threshold:.0%}"
    if change <= -threshold:
        return "bearish", f"gap down：開盤跳空 {change:+.2%} ≤ -{threshold:.0%}"
    return None


# --- 注册表与入口 -------------------------------------------------------------------

_DETECTORS: dict[str, Callable[[pd.DataFrame, int], tuple[str, str] | None]] = {
    "doji": _doji,
    "hammer": _hammer,
    "hanging_man": _hanging_man,
    "shooting_star": _shooting_star,
    "marubozu": _marubozu,
    "bullish_engulfing": _bullish_engulfing,
    "bearish_engulfing": _bearish_engulfing,
    "bullish_harami": _bullish_harami,
    "bearish_harami": _bearish_harami,
    "morning_star": _morning_star,
    "evening_star": _evening_star,
    "three_white_soldiers": _three_white_soldiers,
    "three_black_crows": _three_black_crows,
    "gap": _gap,
}


def detect(df: pd.DataFrame, patterns: list[str] | None = None) -> list[dict]:
    """逐根扫描 K 線型態；回傳按日期排序的 detections。

    df: open/high/low/close/volume 栏位＋DatetimeIndex（纯函数、無 I/O）。
    patterns: 選填子集（见 `_DETECTORS` 鍵）；None ＝ 全組。未知名字 raise ValueError。
    空 df → 空 list。每筆 {"date": "YYYY-MM-DD", "pattern": str,
    "direction": "bullish"|"bearish"|"neutral", "note": str}。
    """
    for col in _REQUIRED:
        if col not in df.columns:
            raise ValueError(f"detect: df missing required column '{col}'")
    selected = list(_DETECTORS) if patterns is None else list(patterns)
    unknown = [name for name in selected if name not in _DETECTORS]
    if unknown:
        raise ValueError(f"detect: unknown pattern(s) {unknown}; allowed: {sorted(_DETECTORS)}")
    if df.empty:
        return []
    detections: list[dict] = []
    for i in range(len(df)):
        day = df.index[i]
        date_str = day.strftime("%Y-%m-%d") if hasattr(day, "strftime") else str(day)
        for name in selected:
            got = _DETECTORS[name](df, i)
            if got is not None:
                direction, note = got
                detections.append(
                    {"date": date_str, "pattern": name, "direction": direction, "note": note}
                )
    detections.sort(key=lambda d: d["date"])
    return detections
