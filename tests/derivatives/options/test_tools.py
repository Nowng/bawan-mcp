"""§3c options tools 測試：註冊、configure seam、error payload、三支工具 happy path。

工具為同步（純計算、無 I/O），故測試亦同步；對照 factor tools 的 async 版本。
"""

from datetime import date, timedelta

import pytest

from bawan.derivatives.options import tools
from bawan.derivatives.options.pricer import black76_price
from bawan.derivatives.options.service import DEFAULT_RATE, OptionsService


class _FakeRegistrar:
    def __init__(self):
        self.tool_names: list[str] = []
        self.annotations: dict[str, dict] = {}

    def tool(self, name=None, annotations=None, **kwargs):
        def deco(fn):
            self.tool_names.append(name or fn.__name__)
            self.annotations[name or fn.__name__] = annotations
            return fn

        return deco


@pytest.fixture(autouse=True)
def _reset_service():
    tools._service = None
    tools._client = None
    yield
    tools._service = None
    tools._client = None


def _expiry(days: int = 91) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


# --- 註冊 ---------------------------------------------------------------------


def test_register_registers_five_readonly_tools():
    registrar = _FakeRegistrar()
    tools.register(registrar)
    assert sorted(registrar.tool_names) == [
        "options_compute_payoffs",
        "options_greeks",
        "options_implied_volatility",
        "options_iv_surface",
        "options_iv_surface_live",
    ]
    for name in registrar.tool_names:
        ann = registrar.annotations[name]
        assert ann["read_only_hint"] is True
        assert ann["destructive_hint"] is False
        assert ann["idempotent_hint"] is True


# --- configure seam -----------------------------------------------------------


def test_tools_without_configure_return_error():
    tools._service = None
    result = tools.options_implied_volatility(5.0, 100.0, 100.0, _expiry())
    assert result["status"] == "error"
    assert "configure" in result["error"]


# --- happy paths --------------------------------------------------------------


def test_options_implied_volatility_success():
    tools.configure(OptionsService())
    vol = 0.3
    exp = _expiry()
    t = (date.fromisoformat(exp) - date.today()).days / 365.0
    price = black76_price(100.0, 100.0, t, DEFAULT_RATE, vol, "call")
    result = tools.options_implied_volatility(price, 100.0, 100.0, exp)
    assert result["status"] == "success"
    assert result["implied_volatility"] == pytest.approx(vol, abs=1e-4)


def test_options_greeks_success():
    tools.configure(OptionsService())
    result = tools.options_greeks(100.0, 100.0, _expiry(), 0.25, option_type="call")
    assert result["status"] == "success"
    assert 0.0 < result["delta"] < 1.0
    assert result["gamma"] > 0


def test_options_iv_surface_success():
    tools.configure(OptionsService())
    vol = 0.25
    rows = [
        {
            "strike": 100.0,
            "option_type": "call",
            "expiry": _expiry(),
            "settlement_price": black76_price(100.0, 100.0, 0.25, DEFAULT_RATE, vol, "call"),
            "open_interest": 100,
        }
    ]
    result = tools.options_iv_surface(rows, 100.0)
    assert result["status"] == "success"
    assert result["solved"] == 1
    assert result["summary"]["atm_call_strike"] == 100.0


# --- error paths --------------------------------------------------------------


def test_options_implied_volatility_bad_input_returns_error():
    tools.configure(OptionsService())
    result = tools.options_implied_volatility(-1.0, 100.0, 100.0, _expiry())
    assert result["status"] == "error"
    assert "market_price" in result["error"]


def test_options_iv_surface_all_bad_returns_error():
    tools.configure(OptionsService())
    result = tools.options_iv_surface([{"strike": 0.0}], 100.0)
    assert result["status"] == "error"


def test_options_greeks_bad_option_type_returns_error():
    tools.configure(OptionsService())
    result = tools.options_greeks(100.0, 100.0, _expiry(), 0.25, option_type="future")
    assert result["status"] == "error"
    assert "option_type" in result["error"]
