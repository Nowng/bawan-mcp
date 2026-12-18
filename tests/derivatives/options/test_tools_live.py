"""§3C follow-up：options live-fetch wrapper 測試（hermetic，無真實網路）。

覆蓋：
- 純函式：third_wednesday／resolve_contract_month／_positive_float／parity_fallback_f。
- fetch_txo_settlements：token 缺席 raises；FinMind 解析／轉換（contract_date 過濾、
  settlement_price→close 備援、無正價列剔除）。
- build_live_surface：F 解析順序（explicit→taifex→parity）＋provenance＋錯誤路徑。
- options_iv_surface_live 工具：未 configure／成功／上游失敗三条路徑。
"""

from __future__ import annotations

import contextlib
from datetime import date

import pytest

from bawan.derivatives.options import live_source, tools
from bawan.derivatives.options.live_source import (
    _parse_ym,
    _positive_float,
    build_live_surface,
    fetch_txo_settlements,
    parity_fallback_f,
    resolve_contract_month,
    third_wednesday,
)
from bawan.derivatives.options.pricer import black76_price, time_to_expiry_years
from bawan.derivatives.options.service import DEFAULT_RATE, OptionsService

_TRADE_DATE = date(2026, 12, 18)
_CONTRACT_MONTH = "202701"
_EXPIRY = third_wednesday(2027, 1)
_F = 30000.0
_VOL = 0.25
_STRIKES = (29000.0, 30000.0, 31000.0)


def _solvable_rows(strikes=_STRIKES, vol=_VOL, f=_F, expiry=_EXPIRY, rate=DEFAULT_RATE):
    """用 Black-76 在已知 vol 下生成可反解的 call／put 列（服務端 IV 應回收 ≈vol）。"""
    t_years = time_to_expiry_years(expiry, _TRADE_DATE)
    rows = []
    for strike in strikes:
        for option_type in ("call", "put"):
            price = black76_price(f, strike, t_years, rate, vol, option_type)
            rows.append(
                {
                    "strike": strike,
                    "option_type": option_type,
                    "expiry": expiry,
                    "market_price": price,
                    "open_interest": 5,
                    "option_id": f"{option_type[0].upper()}{int(strike)}",
                }
            )
    return rows


@pytest.fixture(autouse=True)
def _reset_seam():
    tools._service = None
    tools._client = None
    yield
    tools._service = None
    tools._client = None


# --- third_wednesday / resolve_contract_month ---------------------------------------


def test_third_wednesday_is_third_wednesday():
    # 2027-01：1 月週三為 6、13、20、27 → 第三個＝2027-01-20。
    assert third_wednesday(2027, 1) == date(2027, 1, 20)
    assert third_wednesday(2027, 1).weekday() == 2  # 必為週三


def test_resolve_contract_month_rolls_forward():
    # trade_date 早於当月第三個週三 → 取当月。
    assert resolve_contract_month(date(2026, 1, 5)) == "202601"
    # trade_date 晚於当月第三個週三 → 向後滾到次月。
    assert resolve_contract_month(date(2026, 1, 25)) == "202602"


def test_parse_ym_accepts_and_rejects():
    assert _parse_ym("202701") == (2027, 1)
    assert _parse_ym("2027-01") == (2027, 1)  # 非數字字元剔除
    with pytest.raises(ValueError):
        _parse_ym("bad")
    with pytest.raises(ValueError):
        _parse_ym("27")  # 不足 6 位數


# --- _positive_float ----------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (3000.0, 3000.0),
        ("1234.5", 1234.5),
        (0, None),
        (-5, None),
        (None, None),
        (True, None),  # bool 排除
        ("abc", None),
        (float("nan"), None),
        (float("inf"), None),
    ],
)
def test_positive_float(value, expected):
    assert _positive_float(value) == expected


# --- parity_fallback_f --------------------------------------------------------------


def test_parity_fallback_recovers_f():
    rows = _solvable_rows()
    t_years = time_to_expiry_years(_EXPIRY, _TRADE_DATE)
    implied = parity_fallback_f(rows, DEFAULT_RATE, _EXPIRY, _TRADE_DATE)
    assert implied is not None
    # put-call parity：C-P=disc·(F-K) → K+(C-P)/disc=F；同履約價三組 → 中位數≈F。
    assert implied == pytest.approx(_F, abs=0.5)
    assert t_years > 0


def test_parity_fallback_no_pairs_returns_none():
    rows = [{"strike": 30000.0, "option_type": "call", "market_price": 100.0}]
    assert parity_fallback_f(rows, DEFAULT_RATE, _EXPIRY, _TRADE_DATE) is None


def test_parity_fallback_bad_expiry_returns_none():
    rows = _solvable_rows()
    assert parity_fallback_f(rows, DEFAULT_RATE, "not-a-date", _TRADE_DATE) is None


# --- fetch_txo_settlements ----------------------------------------------------------


async def test_fetch_txo_requires_token(monkeypatch):
    monkeypatch.delenv("FINMIND_API_TOKEN", raising=False)
    with pytest.raises(RuntimeError):
        await fetch_txo_settlements(_TRADE_DATE, _CONTRACT_MONTH)


class _FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


@contextlib.asynccontextmanager
async def _fake_create_client(settings=None, transport=None):
    yield object()


async def test_fetch_txo_parses_and_filters(monkeypatch):
    monkeypatch.setenv("FINMIND_API_TOKEN", "tok")
    monkeypatch.setattr(live_source, "create_client", _fake_create_client)
    payload = {
        "status": 200,
        "msg": "success",
        "data": [
            # 有效：settlement_price 優先。
            {
                "contract_date": "202701",
                "call_put": "call",
                "strike_price": 30000,
                "settlement_price": 1200,
                "close": 1210,
                "open_interest": 100,
                "option_id": "C1",
            },
            {
                "contract_date": "202701",
                "call_put": "put",
                "strike_price": 30000,
                "settlement_price": 1100,
                "close": 1110,
                "open_interest": 50,
                "option_id": "P1",
            },
            # 備援：settlement 缺席 → close。
            {
                "contract_date": "202701",
                "call_put": "call",
                "strike_price": 29000,
                "settlement_price": None,
                "close": 800,
                "open_interest": 0,
                "option_id": "C2",
            },
            # 剔除：錯誤月份。
            {
                "contract_date": "202702",
                "call_put": "call",
                "strike_price": 30000,
                "settlement_price": 999,
                "option_id": "X",
            },
            # 剔除：無正市場價。
            {
                "contract_date": "202701",
                "call_put": "call",
                "strike_price": 30000,
                "settlement_price": 0,
                "close": 0,
                "option_id": "Z",
            },
        ],
    }

    async def _fake_resilient(*args, **kwargs):
        return _FakeResponse(payload)

    monkeypatch.setattr(live_source, "request_resilient", _fake_resilient)
    rows = await fetch_txo_settlements(_TRADE_DATE, _CONTRACT_MONTH)

    assert len(rows) == 3
    by_key = {(r["strike"], r["option_type"]): r for r in rows}
    assert by_key[(30000.0, "call")]["market_price"] == 1200.0  # settlement 優先
    assert by_key[(30000.0, "put")]["open_interest"] == 50
    assert by_key[(29000.0, "call")]["market_price"] == 800.0  # close 備援
    assert all(r["expiry"] == _EXPIRY for r in rows)


async def test_fetch_txo_non_200_raises(monkeypatch):
    monkeypatch.setenv("FINMIND_API_TOKEN", "tok")
    monkeypatch.setattr(live_source, "create_client", _fake_create_client)

    async def _fake_resilient(*args, **kwargs):
        return _FakeResponse({"status": 400, "msg": "Your level is register..."})

    monkeypatch.setattr(live_source, "request_resilient", _fake_resilient)
    with pytest.raises(RuntimeError):
        await fetch_txo_settlements(_TRADE_DATE, _CONTRACT_MONTH)


# --- build_live_surface：F 解析順序＋provenance＋錯誤路徑 ----------------------------


async def test_build_live_surface_uses_taifex_f(monkeypatch):
    service = OptionsService()
    f_taifex = 30500.0
    rows = _solvable_rows(f=f_taifex)  # 以同一 F 生成，令全數可反解。

    async def _fake_txo(*args, **kwargs):
        return rows

    monkeypatch.setattr(live_source, "fetch_txo_settlements", _fake_txo)
    monkeypatch.setattr(live_source, "fetch_futures_settlement", lambda c, td, cm: f_taifex)
    surface = await build_live_surface(service, None, _TRADE_DATE, contract_month=_CONTRACT_MONTH)
    assert surface["status"] == "success"
    assert surface["provenance"]["futures_price_source"] == "taifex"
    assert surface["provenance"]["futures_price"] == f_taifex
    assert surface["solved"] == len(rows)


async def test_build_live_surface_parity_fallback(monkeypatch):
    service = OptionsService()
    rows = _solvable_rows()  # 以 _F=30000 生成；parity 應還原 30000。

    async def _fake_txo(*args, **kwargs):
        return rows

    monkeypatch.setattr(live_source, "fetch_txo_settlements", _fake_txo)
    monkeypatch.setattr(live_source, "fetch_futures_settlement", lambda c, td, cm: None)
    surface = await build_live_surface(service, None, _TRADE_DATE, contract_month=_CONTRACT_MONTH)
    assert surface["provenance"]["futures_price_source"] == "parity"
    assert surface["provenance"]["futures_price"] == pytest.approx(_F, abs=0.5)
    assert surface["solved"] == len(rows)


async def test_build_live_surface_explicit_f_wins(monkeypatch):
    service = OptionsService()

    async def _fake_txo(*args, **kwargs):
        return _solvable_rows(f=29000.0)

    def _fail_if_called(*args, **kwargs):
        raise AssertionError("futures_price explicit 時不得 Consult TAIFEX")

    monkeypatch.setattr(live_source, "fetch_txo_settlements", _fake_txo)
    monkeypatch.setattr(live_source, "fetch_futures_settlement", _fail_if_called)
    surface = await build_live_surface(
        service, None, _TRADE_DATE, contract_month=_CONTRACT_MONTH, futures_price=29000.0
    )
    assert surface["provenance"]["futures_price_source"] == "explicit"
    assert surface["provenance"]["futures_price"] == 29000.0


async def test_build_live_surface_no_rows_raises(monkeypatch):
    service = OptionsService()

    async def _empty_txo(*args, **kwargs):
        return []

    monkeypatch.setattr(live_source, "fetch_txo_settlements", _empty_txo)
    with pytest.raises(RuntimeError):
        await build_live_surface(service, None, _TRADE_DATE, contract_month=_CONTRACT_MONTH)


async def test_build_live_surface_unresolved_f_raises(monkeypatch):
    service = OptionsService()

    async def _txo_call_only(*args, **kwargs):
        # 只有 call、無 put 對 → parity 不可行；TAIFEX 亦 None → F 不可解。
        return [
            {
                "strike": 30000.0,
                "option_type": "call",
                "expiry": _EXPIRY,
                "market_price": 100.0,
                "open_interest": 0,
            }
        ]

    monkeypatch.setattr(live_source, "fetch_txo_settlements", _txo_call_only)
    monkeypatch.setattr(live_source, "fetch_futures_settlement", lambda c, td, cm: None)
    with pytest.raises(RuntimeError):
        await build_live_surface(service, None, _TRADE_DATE, contract_month=_CONTRACT_MONTH)


# --- options_iv_surface_live 工具 ---------------------------------------------------


async def test_live_tool_requires_configure():
    result = await tools.options_iv_surface_live(trade_date="2026-12-18")
    assert result["status"] == "error"
    assert "configure" in result["error"]


async def test_live_tool_success(monkeypatch):
    tools.configure(OptionsService(), client=None)
    rows = _solvable_rows()

    async def _fake_txo(*args, **kwargs):
        return rows

    monkeypatch.setattr(live_source, "fetch_txo_settlements", _fake_txo)
    monkeypatch.setattr(live_source, "fetch_futures_settlement", lambda c, td, cm: _F)
    result = await tools.options_iv_surface_live(
        trade_date="2026-12-18", contract_month=_CONTRACT_MONTH
    )
    assert result["status"] == "success"
    assert result["provenance"]["futures_price_source"] == "taifex"
    assert result["solved"] == len(rows)
    # 已知 vol=0.25 生成 → 反解均值應接近 0.25。
    assert result["summary"]["mean_iv"] == pytest.approx(_VOL, abs=0.05)


async def test_live_tool_propagates_upstream_failure(monkeypatch):
    tools.configure(OptionsService(), client=None)

    async def _boom(*args, **kwargs):
        raise RuntimeError("FinMind TXO fetch failed: status=400")

    monkeypatch.setattr(live_source, "fetch_txo_settlements", _boom)
    result = await tools.options_iv_surface_live(
        trade_date="2026-12-18", contract_month=_CONTRACT_MONTH
    )
    assert result["status"] == "error"
    assert "FinMind" in result["error"]


async def test_live_tool_bad_date_returns_error():
    tools.configure(OptionsService(), client=None)
    result = await tools.options_iv_surface_live(trade_date="not-a-date")
    assert result["status"] == "error"
