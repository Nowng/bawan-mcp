"""Golden-vector tests for bawan.technical.indicators (the TWSE list-based port).

Expected vectors were recorded OFFLINE by running the reference module
``TWSEMCPServer/utils/indicators.py`` (pure stdlib, no API) over the input
series below, then hardcoded here; each expected vector cites the reference
behavior it pins (window seeding, None warmup, and the TW charting
conventions named in the reference module docstring: KD(9,3,3) seeded at 50,
Wilder RSI, MACD(12,26,9) DIF/MACD(signal)/OSC, Bollinger(20, 2σ population)).
Recorded values are rounded to 10 decimals; comparisons use abs=1e-9.

Input series: 40 deterministic closes (sawtooth up-trend with pullbacks),
highs = close + 1.0, lows = close - 1.0.
"""

import pytest

from bawan.technical.indicators import bollinger, ema, kd, macd, rsi, sma

# Input series (40 bars, oldest-first).
CLOSES = [
    100, 102, 101, 103, 105, 104, 106, 108, 107, 109,
    111, 110, 112, 114, 113, 115, 117, 116, 118, 120,
    119, 121, 123, 122, 124, 126, 125, 127, 129, 128,
    130, 132, 131, 133, 135, 134, 136, 138, 137, 139,
]
HIGHS = [c + 1.0 for c in CLOSES]
LOWS = [c - 1.0 for c in CLOSES]


def _assert_vector(actual, expected):
    """Exact None positions, then float values within abs=1e-9 of the recorded reference."""
    assert len(actual) == len(expected)
    for i, (a, e) in enumerate(zip(actual, expected, strict=True)):
        if e is None:
            assert a is None, f"index {i}: expected None (warmup), got {a!r}"
        else:
            assert a is not None, f"index {i}: expected {e!r}, got None"
            assert a == pytest.approx(e, abs=1e-9), f"index {i}: {a!r} != {e!r}"


# sma(CLOSES, 5): reference sma() — running window sum, None until index n-1.
EXPECTED_SMA_5 = [
     None, None, None, None, 102.2, 103.0, 103.8, 105.2, 106.0, 106.8, 108.2, 109.0, 109.8, 111.2,
     112.0, 112.8, 114.2, 115.0, 115.8, 117.2, 118.0, 118.8, 120.2, 121.0, 121.8, 123.2, 124.0,
     124.8, 126.2, 127.0, 127.8, 129.2, 130.0, 130.8, 132.2, 133.0, 133.8, 135.2, 136.0, 136.8,
]


# ema(CLOSES, 10): reference ema() — seeded with the SMA of the first 10 values (index 9), then k=2/(n+1) recursion.
EXPECTED_EMA_10 = [
     None, None, None, None, None, None, None, None, None, 104.5, 105.6818181818, 106.4669421488,
     107.4729526672, 108.6596885459, 109.448836083, 110.4581386133, 111.6475679564, 112.438919237,
     113.4500248303, 114.6409294066, 115.4334876963, 116.4455808424, 117.6372934165, 118.4305127954,
     119.4431468326, 120.6353019539, 121.4288834168, 122.4418137047, 123.6342112129, 124.4279909924,
     125.4410835392, 126.6336138048, 127.4275022039, 128.4406836214, 129.6332865993, 130.4272344904,
     131.440464583, 132.6331073861, 133.4270878614, 134.4403446138,
]


# rsi(CLOSES, 14): reference rsi() — Wilder smoothing; first value at index 14 = 100 - 100/(1 + avg_gain/avg_loss), averaged over the first 14 diffs.
EXPECTED_RSI_14 = [
     None, None, None, None, None, None, None, None, None, None, None, None, None, None,
     78.2608695652, 80.122324159, 81.8005599828, 78.2435066479, 80.1066909207, 81.7864471663,
     78.2296013537, 80.0941711354, 81.7751452259, 78.2184657071, 80.0841452095, 81.7660947018,
     78.2095484168, 80.0761166833, 81.7588473467, 78.2024077937, 80.0696878209, 81.753044068,
     78.1966900075, 80.0645400168, 81.7483972276, 78.1921116408, 80.0604180782, 81.7446764437,
     78.188445696, 80.0571176191,
]


# kd(HIGHS, LOWS, CLOSES) %K: reference kd() — RSV over the 9-day range, K=(2/3)·K+(1/3)·RSV seeded at 50; first value at index 8.
EXPECTED_KD_K = [
     None, None, None, None, None, None, None, None, 60.0, 70.0, 77.2222222222, 78.1481481481,
     82.0987654321, 85.2880658436, 83.5253772291, 85.6835848194, 87.6779454351, 85.1186302901,
     86.7457535267, 88.3860579067, 85.5907052711, 87.0604701808, 88.5958690094, 85.7305793396,
     87.1537195597, 88.658035262, 85.772023508, 87.1813490054, 88.6764548925, 85.7843032616,
     87.1895355078, 88.6819125607, 85.7879417072, 87.1919611381, 88.6835296476, 85.7890197651,
     87.1926798434, 88.6840087845, 85.7893391897, 87.1928927931,
]


# kd(HIGHS, LOWS, CLOSES) %D: reference kd() — D=(2/3)·D+(1/3)·K seeded at 50; first value at index 8.
EXPECTED_KD_D = [
     None, None, None, None, None, None, None, None, 53.3333333333, 58.8888888889, 65.0,
     69.3827160494, 73.621399177, 77.5102880658, 79.5153177869, 81.5714067977, 83.6069196769,
     84.1108232146, 84.9891333187, 86.1214415147, 85.9445294335, 86.3165096826, 87.0762961249,
     86.6277238631, 86.803055762, 87.421382262, 86.8715960107, 86.9748470089, 87.5420496368,
     86.9561341784, 87.0339346215, 87.5832606012, 86.9848209699, 87.0538676926, 87.5970883443,
     86.9943988179, 87.0604924931, 87.6016645902, 86.9975561233, 87.0626683466,
]


# macd(CLOSES) DIF: reference macd() — EMA(12) - EMA(26); defined from index 25 (slow EMA seed).
EXPECTED_MACD_DIF = [
     None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, 7.0781842657, 6.9833156804, 6.9889506557,
     7.0732635206, 6.9789415371, 6.9850546094, 7.0697864511, 6.9758323504, 6.9822690824,
     7.0672862475, 6.9735841832, 6.9802439996, 7.0654590239, 6.9719328005, 6.9787492032,
]


# macd(CLOSES) signal: reference macd() — EMA(9) of DIF from its first valid index; defined from index 33.
EXPECTED_MACD_SIGNAL = [
     None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None,
     None, 7.0128442392, 7.0237326409, 7.0137029493, 7.0070111594, 7.0187007323, 7.0093471459,
     7.0032275574,
]


# macd(CLOSES) OSC: reference macd() — DIF - signal, same warmup as the signal line.
EXPECTED_MACD_OSC = [
     None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None,
     None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None,
     None, -0.0305751568, 0.0435536066, -0.0401187662, -0.0267671598, 0.0467582916, -0.0374143454,
     -0.0244783541,
]


# bollinger(CLOSES) upper: reference bollinger() — mid + 2·population-σ (20-day window); defined from index 19.
EXPECTED_BB_UPPER = [
     None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None,
     None, None, None, 121.2542727241, 122.0325625947, 123.1542727241, 124.2542727241,
     125.0325625947, 126.1542727241, 127.2542727241, 128.0325625947, 129.1542727241, 130.2542727241,
     131.0325625947, 132.1542727241, 133.2542727241, 134.0325625947, 135.1542727241, 136.2542727241,
     137.0325625947, 138.1542727241, 139.2542727241, 140.0325625947, 141.1542727241,
]


# bollinger(CLOSES) middle: reference bollinger() — the 20-day SMA.
EXPECTED_BB_MID = [
     None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None,
     None, None, None, 109.55, 110.5, 111.45, 112.55, 113.5, 114.45, 115.55, 116.5, 117.45, 118.55,
     119.5, 120.45, 121.55, 122.5, 123.45, 124.55, 125.5, 126.45, 127.55, 128.5, 129.45,
]


# bollinger(CLOSES) lower: reference bollinger() — mid - 2·population-σ.
EXPECTED_BB_LOWER = [
     None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None,
     None, None, None, 97.8457272759, 98.9674374053, 99.7457272759, 100.8457272759, 101.9674374053,
     102.7457272759, 103.8457272759, 104.9674374053, 105.7457272759, 106.8457272759, 107.9674374053,
     108.7457272759, 109.8457272759, 110.9674374053, 111.7457272759, 112.8457272759, 113.9674374053,
     114.7457272759, 115.8457272759, 116.9674374053, 117.7457272759,
]


def test_sma_matches_recorded_reference():
    _assert_vector(sma(CLOSES, 5), EXPECTED_SMA_5)


def test_ema_matches_recorded_reference():
    _assert_vector(ema(CLOSES, 10), EXPECTED_EMA_10)


def test_rsi_matches_recorded_reference():
    _assert_vector(rsi(CLOSES, 14), EXPECTED_RSI_14)


def test_kd_matches_recorded_reference():
    k_out, d_out = kd(HIGHS, LOWS, CLOSES)
    _assert_vector(k_out, EXPECTED_KD_K)
    _assert_vector(d_out, EXPECTED_KD_D)


def test_macd_matches_recorded_reference():
    dif, sig, osc = macd(CLOSES)
    _assert_vector(dif, EXPECTED_MACD_DIF)
    _assert_vector(sig, EXPECTED_MACD_SIGNAL)
    _assert_vector(osc, EXPECTED_MACD_OSC)


def test_bollinger_matches_recorded_reference():
    upper, mid, lower = bollinger(CLOSES)
    _assert_vector(upper, EXPECTED_BB_UPPER)
    _assert_vector(mid, EXPECTED_BB_MID)
    _assert_vector(lower, EXPECTED_BB_LOWER)


# --- hand-computed anchors (document the reference's seeding conventions) ---


def test_hand_computed_anchors():
    # sma(CLOSES, 5)[4] = (100+102+101+103+105)/5 = 102.2 — first window mean,
    # defined exactly at index n-1 (reference sma(): `window_sum / n if i >= n - 1`).
    assert sma(CLOSES, 5)[4] == pytest.approx(102.2)
    assert sma(CLOSES, 5)[:4] == [None] * 4

    # ema(CLOSES, 10)[9] = mean(first 10 closes) = 1045/10 = 104.5 — the SMA seed
    # (reference ema(): `prev = sum(values[:n]) / n; out[n - 1] = prev`).
    assert ema(CLOSES, 10)[9] == pytest.approx(104.5)
    assert ema(CLOSES, 10)[:9] == [None] * 9

    # kd first values (index 8): max(highs[0..8]) = 109.0 (highs[7] = 108+1),
    # min(lows[0..8]) = 99.0 (lows[0] = 100-1), closes[8] = 107 →
    # RSV = (107 - 99) / (109 - 99) * 100 = 80.0; K = (2/3)·50 + (1/3)·80 = 60.0
    # (seeded at 50 per the reference kd() docstring), D = (2/3)·50 + (1/3)·60.
    k_out, d_out = kd(HIGHS, LOWS, CLOSES)
    assert k_out[8] == pytest.approx(60.0)
    assert d_out[8] == pytest.approx(50.0 * 2 / 3 + 60.0 / 3)


def test_short_series_guards_are_all_none():
    """Reference guard behavior: outputs are all-None until the indicator's
    warmup is satisfiable (reference early-returns / never-fills loops)."""
    short = [1.0, 2.0, 3.0, 4.0]  # 4 bars
    assert sma(short, 5) == [None] * 4            # window never fills
    assert ema(short, 10) == [None] * 4           # `if len(values) < n: return out`
    assert rsi(short, 14) == [None] * 4           # `if len(closes) <= n: return out`
    k, d = kd([5.0] * 4, [1.0] * 4, short, n=9)   # loop starts at n-1=8 > len
    assert k == [None] * 4 and d == [None] * 4
    dif, sig, osc = macd(short)                   # both EMAs all-None → everything None
    assert dif == [None] * 4 and sig == [None] * 4 and osc == [None] * 4
    upper, mid, lower = bollinger(short, n=20)    # mid all-None → bands never fill
    assert upper == [None] * 4 and mid == [None] * 4 and lower == [None] * 4
