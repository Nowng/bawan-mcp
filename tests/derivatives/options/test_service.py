"""§3c OptionsService 測試：IV／Greeks／IV 曲面 happy path＋輸入驗證＋rate  coerce。"""

from datetime import date, timedelta

import pytest

from bawan.derivatives.options.pricer import black76_price
from bawan.derivatives.options.service import DEFAULT_RATE, MAX_SURFACE_ROWS, OptionsService


@pytest.fixture()
def svc() -> OptionsService:
    return OptionsService()


def _expiry(days: int = 90) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


def _t_for(expiry: str) -> float:
    """Mirror OptionsService 的 T 計價（日曆日／365，as_of＝today），確保定價與反解同一 T。"""
    return (date.fromisoformat(expiry) - date.today()).days / 365.0


# --- implied_volatility --------------------------------------------------------


def test_implied_volatility_round_trip(svc):
    vol = 0.28
    exp = _expiry(91)
    price = black76_price(100.0, 100.0, _t_for(exp), DEFAULT_RATE, vol, "call")
    out = svc.implied_volatility(price, 100.0, 100.0, exp, option_type="call")
    assert out["status"] == "success"
    assert out["implied_volatility"] == pytest.approx(vol, abs=1e-4)
    assert out["price_at_iv"] == pytest.approx(price, abs=1e-6)
    assert out["option_type"] == "call"
    assert out["rate"] == DEFAULT_RATE


def test_implied_volatility_default_rate_is_documented(svc):
    out = svc.implied_volatility(
        black76_price(100.0, 100.0, 0.25, DEFAULT_RATE, 0.2, "put"),
        100.0,
        100.0,
        _expiry(91),
        option_type="put",
    )
    assert out["rate"] == 0.0175


def test_implied_volatility_rejects_bad_inputs(svc):
    with pytest.raises(ValueError):
        svc.implied_volatility(-1.0, 100.0, 100.0, _expiry(91))  # market_price <= 0
    with pytest.raises(ValueError):
        svc.implied_volatility(5.0, 0.0, 100.0, _expiry(91))  # futures_price <= 0
    with pytest.raises(ValueError):
        svc.implied_volatility(5.0, 100.0, 0.0, _expiry(91))  # strike <= 0
    with pytest.raises(ValueError):
        svc.implied_volatility(5.0, 100.0, 100.0, _expiry(91), option_type="future")


def test_implied_volatility_no_solution_raises(svc):
    # 市場價遠超可解區間。
    with pytest.raises(ValueError):
        svc.implied_volatility(1e6, 100.0, 100.0, _expiry(91))


def test_implied_volatility_past_expiry_raises(svc):
    with pytest.raises(ValueError):
        svc.implied_volatility(5.0, 100.0, 100.0, _expiry(-5))


# --- greeks --------------------------------------------------------------------


def test_greeks_success(svc):
    out = svc.greeks(100.0, 100.0, _expiry(91), 0.25, option_type="call")
    assert out["status"] == "success"
    assert 0.0 < out["delta"] < 1.0
    assert out["gamma"] > 0
    assert out["vega"] > 0
    assert out["price"] > 0
    assert out["volatility"] == 0.25


def test_greeks_put_delta_negative(svc):
    out = svc.greeks(100.0, 100.0, _expiry(91), 0.25, option_type="put")
    assert -1.0 < out["delta"] < 0.0


def test_greeks_rejects_bad_volatility(svc):
    with pytest.raises(ValueError):
        svc.greeks(100.0, 100.0, _expiry(91), 0.0)
    with pytest.raises(ValueError):
        svc.greeks(100.0, 100.0, _expiry(91), -0.3)


# --- iv_surface ----------------------------------------------------------------


def _row(strike, kind, price, oi=None, expiry=None):
    row = {
        "strike": strike,
        "option_type": kind,
        "expiry": expiry or _expiry(91),
        "settlement_price": price,
    }
    if oi is not None:
        row["open_interest"] = oi
    return row


def test_iv_surface_success_and_summary(svc):
    vol = 0.25
    t = _t_for(_expiry(91))
    rows = [
        _row(95.0, "call", black76_price(100.0, 95.0, t, DEFAULT_RATE, vol + 0.02, "call"), oi=100),
        _row(100.0, "call", black76_price(100.0, 100.0, t, DEFAULT_RATE, vol, "call"), oi=500),
        _row(105.0, "put", black76_price(100.0, 105.0, t, DEFAULT_RATE, vol + 0.01, "put"), oi=200),
    ]
    out = svc.iv_surface(rows, 100.0)
    assert out["status"] == "success"
    assert out["solved"] == 3
    assert out["skipped"] == []
    summary = out["summary"]
    assert summary["atm_call_strike"] == 100.0
    assert summary["atm_call_iv"] == pytest.approx(vol, abs=1e-4)
    assert summary["min_strike"] == 95.0
    assert summary["max_strike"] == 105.0
    assert summary["mean_iv"] is not None
    assert summary["oi_weighted_iv"] is not None


def test_iv_surface_close_fallback(svc):
    vol = 0.3
    exp = _expiry(91)
    # 無 settlement_price → 用 close。
    rows = [
        {
            "strike": 100.0,
            "option_type": "call",
            "expiry": exp,
            "close": black76_price(100.0, 100.0, _t_for(exp), DEFAULT_RATE, vol, "call"),
        }
    ]
    out = svc.iv_surface(rows, 100.0)
    assert out["solved"] == 1
    assert out["contracts"][0]["implied_volatility"] == pytest.approx(vol, abs=1e-4)


def test_iv_surface_market_price_fallback(svc):
    vol = 0.35
    exp = _expiry(91)
    # 無 settlement_price／close → 用 market_price（與單筆工具及輸出鍵一致）。
    price = black76_price(100.0, 100.0, _t_for(exp), DEFAULT_RATE, vol, "call")
    rows = [
        {
            "strike": 100.0,
            "option_type": "call",
            "expiry": exp,
            "market_price": price,
        }
    ]
    out = svc.iv_surface(rows, 100.0)
    assert out["solved"] == 1
    assert out["contracts"][0]["implied_volatility"] == pytest.approx(vol, abs=1e-4)
    assert out["contracts"][0]["market_price"] == pytest.approx(price, rel=1e-9)


def test_iv_surface_skips_bad_rows(svc):
    vol = 0.25
    good = _row(100.0, "call", black76_price(100.0, 100.0, 0.25, DEFAULT_RATE, vol, "call"))
    bad = {"strike": 0.0, "option_type": "call", "expiry": _expiry(91), "settlement_price": 5.0}
    out = svc.iv_surface([good, bad], 100.0)
    assert out["solved"] == 1
    assert len(out["skipped"]) == 1
    assert out["skipped"][0]["row"] == 1


def test_iv_surface_all_bad_raises(svc):
    with pytest.raises(ValueError):
        svc.iv_surface([{"strike": 0.0}], 100.0)


def test_iv_surface_empty_raises(svc):
    with pytest.raises(ValueError):
        svc.iv_surface([], 100.0)
    with pytest.raises(ValueError):
        svc.iv_surface("not-a-list", 100.0)


def test_iv_surface_too_many_rows_raises(svc):
    rows = [_row(100.0, "call", 5.0)] * (MAX_SURFACE_ROWS + 1)
    with pytest.raises(ValueError):
        svc.iv_surface(rows, 100.0)


# --- rate coercion -------------------------------------------------------------


def test_rate_none_defaults(svc):
    out = svc.greeks(100.0, 100.0, _expiry(91), 0.25, rate=None)
    assert out["rate"] == DEFAULT_RATE


def test_rate_allows_zero_and_negative(svc):
    assert svc.greeks(100.0, 100.0, _expiry(91), 0.25, rate=0.0)["rate"] == 0.0
    assert svc.greeks(100.0, 100.0, _expiry(91), 0.25, rate=-0.01)["rate"] == -0.01


@pytest.mark.parametrize(
    "bad_rate", [True, False, "0.05", float("nan"), float("inf"), [0.05], {"r": 1}]
)
def test_rate_rejects_bad_types(svc, bad_rate):
    with pytest.raises(ValueError):
        svc.greeks(100.0, 100.0, _expiry(91), 0.25, rate=bad_rate)


def test_numeric_strings_rejected_for_prices(svc):
    with pytest.raises(ValueError):
        svc.greeks("100.0", 100.0, _expiry(91), 0.25)
    with pytest.raises(ValueError):
        svc.greeks(True, 100.0, _expiry(91), 0.25)


# --- option_type normalization at service level --------------------------------


def test_option_type_aliases(svc):
    price = black76_price(100.0, 100.0, 0.25, DEFAULT_RATE, 0.25, "call")
    assert (
        svc.implied_volatility(price, 100.0, 100.0, _expiry(91), option_type="C")["option_type"]
        == "call"
    )
    assert (
        svc.implied_volatility(price, 100.0, 100.0, _expiry(91), option_type="CALL")["option_type"]
        == "call"
    )
