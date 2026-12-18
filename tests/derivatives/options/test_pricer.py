"""§3c pricer 數學驗證：put-call parity、IV round-trip、Greeks 有限差分、輸入驗證。

全部純量、無 I/O。有限差分（FD）用中心差分近似解析式導數，驗證 Black-76 實作正確。
"""

import math

import pytest

from bawan.derivatives.options.pricer import (
    black76_price,
    greeks,
    implied_volatility,
    norm_cdf,
    norm_pdf,
    time_to_expiry_years,
)

# 一組代表性輸入：ATM 附近、中期、正利率。
F, K, T, R = 100.0, 100.0, 0.5, 0.05
VOL = 0.25


# --- 基礎函式 ------------------------------------------------------------------


def test_norm_cdf_known_values():
    assert norm_cdf(0.0) == pytest.approx(0.5, abs=1e-12)
    assert norm_cdf(1.96) == pytest.approx(0.975, abs=1e-3)
    assert norm_cdf(-1.96) == pytest.approx(0.025, abs=1e-3)


def test_norm_pdf_known_values():
    assert norm_pdf(0.0) == pytest.approx(0.3989423, abs=1e-6)
    assert norm_pdf(1.0) == pytest.approx(0.2419707, abs=1e-6)


def test_time_to_expiry_years_calendar_convention():
    # 日曆日／365。
    assert time_to_expiry_years("2024-07-01", "2024-01-01") == pytest.approx(182 / 365.0)
    assert time_to_expiry_years("2024-01-01", "2024-01-01") == 0.0


# --- put-call parity -----------------------------------------------------------


@pytest.mark.parametrize("fut,strike", [(100.0, 100.0), (110.0, 95.0), (90.0, 105.0)])
def test_put_call_parity_identity(fut, strike):
    # C − P = disc·(F − K)（Black-76 對期貨標的的 put-call parity）。
    call = black76_price(fut, strike, T, R, VOL, "call")
    put = black76_price(fut, strike, T, R, VOL, "put")
    disc = math.exp(-R * T)
    assert call - put == pytest.approx(disc * (fut - strike), abs=1e-9)


def test_atm_call_equals_put_when_futures_equals_strike():
    call = black76_price(100.0, 100.0, T, R, VOL, "call")
    put = black76_price(100.0, 100.0, T, R, VOL, "put")
    assert call == pytest.approx(put, abs=1e-9)


# --- IV round-trip -------------------------------------------------------------


@pytest.mark.parametrize("vol", [0.10, 0.25, 0.60])
@pytest.mark.parametrize("option_type", ["call", "put"])
def test_implied_volatility_round_trip(vol, option_type):
    price = black76_price(F, K, T, R, vol, option_type)
    recovered = implied_volatility(price, F, K, T, R, option_type)
    assert recovered == pytest.approx(vol, abs=1e-6)


def test_implied_volatility_deep_itm_round_trip():
    # 深度價內（K 遠低於 F）仍須收斂。
    vol = 0.30
    price = black76_price(100.0, 70.0, T, R, vol, "call")
    assert implied_volatility(price, 100.0, 70.0, T, R, "call") == pytest.approx(vol, abs=1e-6)


# --- Greeks 有限差分驗證 -------------------------------------------------------


def _fd_delta(fut, strike, t, r, vol, kind, h=1e-4):
    return (
        black76_price(fut + h, strike, t, r, vol, kind)
        - black76_price(fut - h, strike, t, r, vol, kind)
    ) / (2 * h)


def _fd_gamma(fut, strike, t, r, vol, kind, h=1e-3):
    return (
        black76_price(fut + h, strike, t, r, vol, kind)
        - 2 * black76_price(fut, strike, t, r, vol, kind)
        + black76_price(fut - h, strike, t, r, vol, kind)
    ) / (h * h)


def _fd_vega(fut, strike, t, r, vol, kind, h=1e-4):
    return (
        black76_price(fut, strike, t, r, vol + h, kind)
        - black76_price(fut, strike, t, r, vol - h, kind)
    ) / (2 * h)


def _fd_theta(fut, strike, t, r, vol, kind, h=1e-4):
    # theta = ∂price/∂t = −∂price/∂T（T 隨時間遞減）。
    return -(
        black76_price(fut, strike, t + h, r, vol, kind)
        - black76_price(fut, strike, t - h, r, vol, kind)
    ) / (2 * h)


@pytest.mark.parametrize("kind", ["call", "put"])
def test_greeks_finite_differences_match_analytic(kind):
    g = greeks(F, K, T, R, VOL, kind)
    assert g["delta"] == pytest.approx(_fd_delta(F, K, T, R, VOL, kind), rel=1e-5)
    assert g["gamma"] == pytest.approx(_fd_gamma(F, K, T, R, VOL, kind), rel=1e-4)
    assert g["vega"] == pytest.approx(_fd_vega(F, K, T, R, VOL, kind), rel=1e-5)
    assert g["theta"] == pytest.approx(_fd_theta(F, K, T, R, VOL, kind), rel=1e-3)


@pytest.mark.parametrize("kind", ["call", "put"])
def test_greeks_sign_and_range_sanity(kind):
    g = greeks(F, K, T, R, VOL, kind)
    assert g["gamma"] > 0
    assert g["vega"] > 0
    if kind == "call":
        assert 0.0 < g["delta"] < 1.0
    else:
        assert -1.0 < g["delta"] < 0.0


def test_greeks_price_matches_black76_price():
    g = greeks(F, K, T, R, VOL, "call")
    assert g["price"] == pytest.approx(black76_price(F, K, T, R, VOL, "call"), abs=1e-12)


# --- 輸入驗證 ------------------------------------------------------------------


@pytest.mark.parametrize(
    "kwargs",
    [
        {"futures_price": 0.0},
        {"futures_price": -5.0},
        {"strike": 0.0},
        {"strike": -1.0},
        {"t_years": 0.0},
        {"t_years": -0.1},
        {"vol": 0.0},
        {"vol": -0.2},
        {"rate": float("nan")},
        {"rate": float("inf")},
    ],
)
def test_price_validates_inputs(kwargs):
    base = {
        "futures_price": F,
        "strike": K,
        "t_years": T,
        "rate": R,
        "vol": VOL,
        "option_type": "call",
    }
    base.update(kwargs)
    with pytest.raises(ValueError):
        black76_price(**base)


def test_option_type_normalization():
    assert black76_price(F, K, T, R, VOL, "C") == pytest.approx(
        black76_price(F, K, T, R, VOL, "call")
    )
    assert black76_price(F, K, T, R, VOL, "P") == pytest.approx(
        black76_price(F, K, T, R, VOL, "put")
    )
    with pytest.raises(ValueError):
        black76_price(F, K, T, R, VOL, "straddle")


def test_implied_volatility_outside_bracket_raises():
    # 市場價遠高于可解區間（無解）→ ValueError。
    with pytest.raises(ValueError):
        implied_volatility(1e6, F, K, T, R, "call")


def test_implied_volatility_nonpositive_market_price_raises():
    with pytest.raises(ValueError):
        implied_volatility(0.0, F, K, T, R, "call")
