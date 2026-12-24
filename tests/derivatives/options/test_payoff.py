"""§3c payoff 純函式驗證：合成組合解析解對照、breakeven 插值、grid 展開、輸入驗證。

全部純量、無 I/O、無 mock。符號慣例：long 付權利金（pnl 扣 premium）、short 收權利金
（pnl 加 premium）；type="stock" 的 premium 欄位＝持股成本（買入均價）。
"""

import pytest

from bawan.derivatives.options.payoff import compute_payoffs

EXP = "2027-01-20"


def _leg(**kw):
    base = {"type": "call", "side": "long", "strike": 100.0, "expiry": EXP}
    base.update(kw)
    return base


def _pnl_at(result, price):
    for pt in result["points"]:
        if abs(pt["price"] - price) < 1e-12:
            return pt["pnl"]
    raise AssertionError(f"price {price} not in grid")


# --- straddle（買跨式） ----------------------------------------------------------


def test_straddle_analytic():
    legs = [
        _leg(type="call", premium=5.0),
        _leg(type="put", premium=3.0),
    ]
    grid = [float(s) for s in range(90, 111)]
    r = compute_payoffs(legs, underlying_price=100.0, price_grid=grid)
    # PnL(S) = max(S-100,0)+max(100-S,0) - 8
    assert _pnl_at(r, 100.0) == pytest.approx(-8.0, abs=1e-9)
    r2 = compute_payoffs(legs, underlying_price=100.0, price_grid=[80.0, 92.0, 100.0, 108.0, 120.0])
    assert _pnl_at(r2, 120.0) == pytest.approx(12.0, abs=1e-9)
    assert _pnl_at(r2, 80.0) == pytest.approx(12.0, abs=1e-9)
    assert r2["breakevens"] == pytest.approx([92.0, 108.0], abs=1e-9)


def test_straddle_quantity_scaling():
    legs = [
        _leg(type="call", premium=5.0, quantity=2),
        _leg(type="put", premium=3.0),
    ]
    r = compute_payoffs(legs, underlying_price=100.0, price_grid=[100.0])
    assert _pnl_at(r, 100.0) == pytest.approx(-13.0, abs=1e-9)


# --- bull spread ----------------------------------------------------------------


def test_bull_spread_analytic():
    legs = [
        _leg(type="call", strike=95.0, premium=6.0),
        _leg(type="call", strike=105.0, side="short", premium=2.0),
    ]
    grid = [float(s) for s in range(90, 111)]
    r = compute_payoffs(legs, underlying_price=100.0, price_grid=grid)
    # S<=95: -6+2 = -4；S>=105: 10-6+2 = 6；BE = 99
    assert _pnl_at(r, 90.0) == pytest.approx(-4.0, abs=1e-9)
    assert _pnl_at(r, 110.0) == pytest.approx(6.0, abs=1e-9)
    assert r["breakevens"] == pytest.approx([99.0], abs=1e-9)


# --- covered call（正股＋賣call） --------------------------------------------------


def test_covered_call_with_stock_leg():
    legs = [
        {"type": "stock", "side": "long", "premium": 50.0, "quantity": 1000},
        _leg(type="call", strike=55.0, side="short", premium=3.0),
    ]
    r = compute_payoffs(legs, underlying_price=55.0, price_grid=[40.0, 49.997, 60.0])
    # S=60: 1000*(60-50) - (max(60-55,0)-3) = 10000 - 2 = 9998
    assert _pnl_at(r, 60.0) == pytest.approx(9998.0, abs=1e-9)
    # S=40: 1000*(40-50) - (0-3) = -10000 + 3 = -9997
    assert _pnl_at(r, 40.0) == pytest.approx(-9997.0, abs=1e-9)
    # breakeven ≈ 49.997（S<=55 區段：1000*(S-50)+3=0）
    assert r["breakevens"] == pytest.approx([49.997], abs=1e-3)


def test_protective_put():
    legs = [
        {"type": "stock", "side": "long", "premium": 50.0, "quantity": 1000},
        _leg(type="put", strike=45.0, premium=1.5),
    ]
    r = compute_payoffs(legs, underlying_price=50.0, price_grid=[30.0, 45.0, 80.0])
    # S=30: 1000*(30-50) + (45-30) - 1.5 = -19986.5
    assert _pnl_at(r, 30.0) == pytest.approx(-19986.5, abs=1e-9)
    # S=80: 1000*30 - 1.5 = 29998.5
    assert _pnl_at(r, 80.0) == pytest.approx(29998.5, abs=1e-9)


# --- side 符號 --------------------------------------------------------------


def test_short_call_sign_convention():
    legs = [_leg(type="call", strike=100.0, side="short", premium=5.0)]
    r = compute_payoffs(legs, underlying_price=100.0, price_grid=[80.0, 120.0])
    # S=120: -(20-5) = -15；S=80: -(0-5) = +5
    assert _pnl_at(r, 120.0) == pytest.approx(-15.0, abs=1e-9)
    assert _pnl_at(r, 80.0) == pytest.approx(5.0, abs=1e-9)


# --- premium_source -----------------------------------------------------------


def test_premium_source_intrinsic_when_omitted():
    r = compute_payoffs([_leg()], underlying_price=100.0, price_grid=[95.0, 105.0])
    assert r["premium_source"] == "intrinsic"
    assert r["legs_normalized"][0]["premium"] == 0.0


def test_premium_source_user_when_any_leg_provides_premium():
    legs = [_leg(), _leg(type="put", premium=1.0)]
    r = compute_payoffs(legs, underlying_price=100.0, price_grid=[100.0])
    assert r["premium_source"] == "user"


# --- grid 預設與 max profit/loss ------------------------------------------------


def test_default_grid_spans_strikes_pm_10pct():
    legs = [_leg(strike=95.0), _leg(strike=105.0)]
    r = compute_payoffs(legs, underlying_price=100.0)
    prices = [pt["price"] for pt in r["points"]]
    assert prices[0] == pytest.approx(95.0 * 0.9)
    assert prices[-1] == pytest.approx(105.0 * 1.1)
    assert prices == sorted(prices)


def test_max_profit_loss_are_grid_extremes():
    legs = [_leg(type="call", strike=100.0, premium=5.0)]
    r = compute_payoffs(legs, underlying_price=100.0, price_grid=[90.0, 100.0, 120.0])
    # long call：S=90 → -5；S=120 → 15
    assert r["max_loss"] == pytest.approx(-5.0, abs=1e-9)
    assert r["max_profit"] == pytest.approx(15.0, abs=1e-9)


# --- 輸入驗證（ValueError；工具壳負責轉 dict） -----------------------------------


def test_rejects_empty_legs():
    with pytest.raises(ValueError):
        compute_payoffs([], underlying_price=100.0)


def test_rejects_mixed_expiry():
    legs = [_leg(), _leg(type="put", expiry="2027-02-17")]
    with pytest.raises(ValueError):
        compute_payoffs(legs, underlying_price=100.0)


def test_rejects_unknown_type():
    with pytest.raises(ValueError):
        compute_payoffs([_leg(type="forex")], underlying_price=100.0)


def test_rejects_unknown_side():
    with pytest.raises(ValueError):
        compute_payoffs([_leg(side="up")], underlying_price=100.0)


def test_rejects_non_positive_strike():
    with pytest.raises(ValueError):
        compute_payoffs([_leg(strike=0.0)], underlying_price=100.0)


def test_rejects_missing_required_field():
    with pytest.raises(ValueError):
        compute_payoffs([{"type": "call"}], underlying_price=100.0)


def test_rejects_negative_quantity():
    with pytest.raises(ValueError):
        compute_payoffs([_leg(quantity=-1)], underlying_price=100.0)
