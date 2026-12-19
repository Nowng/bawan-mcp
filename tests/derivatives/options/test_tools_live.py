"""§3C follow-up：options live-fetch wrapper 測試（hermetic，無真實網路）。

覆蓋：
- 純函式：third_wednesday／expiry_from_contract_token（月選／W#／F# 對映）／
  resolve_contract_month／_positive_float／parity_fallback_f（含多到期日分組）。
- fetch_txo_settlements：token 缺席 raises；非法 token raises；FinMind 解析／轉換
 （contract_date token 過濾、逐列到期日、settlement_price→close 備援、無正價列剔除）。
- build_live_surface：F 解析順序（explicit→taifex→parity）＋provenance（單／多到期日）＋
  錯誤路徑。
- options_iv_surface_live 工具：未 configure／成功／上游失敗／非法 token 四条路徑。
"""

from __future__ import annotations

import contextlib
from datetime import date

import pytest

from bawan.derivatives.options import live_source, tools
from bawan.derivatives.options.live_source import (
    _parse_ym,
    _positive_float,
    _token_matcher,
    build_live_surface,
    expiry_from_contract_token,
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


# --- expiry_from_contract_token／_token_matcher（週選支援，dataprobe 2026-12-19） ------


def test_expiry_from_contract_token_maps_suffixes():
    # 2027-01：週三 6/13/20/27、週五 1/8/15/22/29。
    assert expiry_from_contract_token("202701") == date(2027, 1, 20)  # 月選：第三週三
    assert expiry_from_contract_token("202701W2") == date(2027, 1, 13)  # 第二週三
    assert expiry_from_contract_token("202701W4") == date(2027, 1, 27)  # 第四週三
    assert expiry_from_contract_token("202701F3") == date(2027, 1, 15)  # 第三週五
    assert expiry_from_contract_token("202701w4") == date(2027, 1, 27)  # case-insensitive
    # W3 可解析＝與月選同日（市場上不出現，dataprobe 實證）。
    assert expiry_from_contract_token("202701W3") == date(2027, 1, 20)


@pytest.mark.parametrize("bad", ["202701W", "202701F", "202701X9", "27", "bad", "", "202701W6"])
def test_expiry_from_contract_token_rejects(bad):
    with pytest.raises(ValueError):
        expiry_from_contract_token(bad)


def test_nth_weekday_out_of_range_raises():
    # 2027-02 週三只有 3/10/17/24 四個 → 第五個不存在。
    with pytest.raises(ValueError):
        expiry_from_contract_token("202702W5")


def test_token_matcher_shapes():
    # 月選：精確＋歷史 F 變體。
    match = _token_matcher("202701")
    assert match("202701") and match("202701F")
    assert not match("202701W4") and not match("202702")
    # 群組：該月 W1-W5／F1-F5。
    group = _token_matcher("202701W")
    assert group("202701W4") and group("202701W5")
    assert not group("202701W9") and not group("202701") and not group("202702W4")
    # 完整 token：精確。
    exact = _token_matcher("202701W4")
    assert exact("202701W4") and not exact("202701W5")
    # 非法形状。
    with pytest.raises(ValueError):
        _token_matcher("202701X")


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
    # 列無自帶 expiry、參數 expiry 非法 → 不可折現 → None。
    rows = [{k: v for k, v in row.items() if k != "expiry"} for row in _solvable_rows()]
    assert parity_fallback_f(rows, DEFAULT_RATE, "not-a-date", _TRADE_DATE) is None


def test_parity_fallback_multi_expiry_groups_per_series():
    # 兩個到期日（月選＋W4）同履約價：各以自己的 T 折現 → 皆還原 F。
    expiry_w4 = date(2026, 12, 23)
    rows = []
    for expiry in (_EXPIRY, expiry_w4):
        rows.extend(_solvable_rows(strikes=(30000.0,), expiry=expiry))
    implied = parity_fallback_f(rows, DEFAULT_RATE, as_of=_TRADE_DATE)
    assert implied == pytest.approx(_F, abs=0.5)


def test_parity_fallback_row_expiry_wins_over_argument():
    # 列自帶有效 expiry 時，參數的非法 expiry 不影響結果。
    rows = _solvable_rows()
    implied = parity_fallback_f(rows, DEFAULT_RATE, "not-a-date", _TRADE_DATE)
    assert implied == pytest.approx(_F, abs=0.5)


# --- fetch_txo_settlements ----------------------------------------------------------


async def test_fetch_txo_requires_token(monkeypatch):
    monkeypatch.delenv("FINMIND_API_TOKEN", raising=False)
    with pytest.raises(RuntimeError):
        await fetch_txo_settlements(_TRADE_DATE, _CONTRACT_MONTH)


async def test_fetch_txo_invalid_token_raises():
    # 非法 token 在碰網路前即抛 ValueError（不需 env token）。
    with pytest.raises(ValueError):
        await fetch_txo_settlements(_TRADE_DATE, "202701X")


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


async def test_fetch_txo_weekly_token_filters_and_expires(monkeypatch):
    # W4 token：僅保留 202612W4 列，到期日＝第四個週三（2026-12-23）。
    monkeypatch.setenv("FINMIND_API_TOKEN", "tok")
    monkeypatch.setattr(live_source, "create_client", _fake_create_client)
    payload = {
        "status": 200,
        "data": [
            {
                "contract_date": "202612W4",
                "call_put": "call",
                "strike_price": 33000,
                "settlement_price": 500,
                "open_interest": 10,
                "option_id": "W4C",
            },
            {
                "contract_date": "202612W4",
                "call_put": "put",
                "strike_price": 33000,
                "settlement_price": 480,
                "open_interest": 5,
                "option_id": "W4P",
            },
            # 剔除：同月但不同系列。
            {
                "contract_date": "202612W5",
                "call_put": "call",
                "strike_price": 33000,
                "settlement_price": 600,
                "option_id": "W5C",
            },
            # 剔除：月選。
            {
                "contract_date": "202612",
                "call_put": "call",
                "strike_price": 33000,
                "settlement_price": 900,
                "option_id": "MC",
            },
        ],
    }

    async def _fake_resilient(*args, **kwargs):
        return _FakeResponse(payload)

    monkeypatch.setattr(live_source, "request_resilient", _fake_resilient)
    rows = await fetch_txo_settlements(_TRADE_DATE, "202612W4")
    assert len(rows) == 2
    assert {r["option_id"] for r in rows} == {"W4C", "W4P"}
    assert all(r["expiry"] == date(2026, 12, 23) for r in rows)


async def test_fetch_txo_group_token_all_weeklies(monkeypatch, caplog):
    # 群組 token 202701W：收全部週三系列；無法解析的列（1 月無 W5）warning＋skip。
    monkeypatch.setenv("FINMIND_API_TOKEN", "tok")
    monkeypatch.setattr(live_source, "create_client", _fake_create_client)
    payload = {
        "status": 200,
        "data": [
            {
                "contract_date": "202701W4",
                "call_put": "call",
                "strike_price": 30000,
                "settlement_price": 500,
                "option_id": "A",
            },
            # 2027-01 只有四個週三 → W5 無法解析。
            {
                "contract_date": "202701W5",
                "call_put": "call",
                "strike_price": 30100,
                "settlement_price": 300,
                "option_id": "BAD",
            },
            # 群組 predicate 直接排除（非 1-5 編號）。
            {
                "contract_date": "202701W9",
                "call_put": "call",
                "strike_price": 30200,
                "settlement_price": 100,
                "option_id": "W9",
            },
            # 月選被群組排除。
            {
                "contract_date": "202701",
                "call_put": "call",
                "strike_price": 30300,
                "settlement_price": 900,
                "option_id": "M",
            },
        ],
    }

    async def _fake_resilient(*args, **kwargs):
        return _FakeResponse(payload)

    monkeypatch.setattr(live_source, "request_resilient", _fake_resilient)
    with caplog.at_level("WARNING", logger="bawan.derivatives.options.live_source"):
        rows = await fetch_txo_settlements(_TRADE_DATE, "202701W")
    assert [r["option_id"] for r in rows] == ["A"]
    assert rows[0]["expiry"] == date(2027, 1, 27)
    assert "202701W5" in caplog.text  # 不可解析列已警告略過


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


async def test_build_live_surface_group_token_provenance(monkeypatch):
    # 群組 token：多到期日 → provenance.expiry=null、expiries 串列；TAIFEX 收 YYYYMM。
    service = OptionsService()
    expiry_a, expiry_b = date(2026, 12, 23), date(2026, 12, 30)
    rows = []
    for expiry in (expiry_a, expiry_b):
        rows.extend(_solvable_rows(strikes=(30000.0,), expiry=expiry))

    seen_months = []

    async def _fake_txo(*args, **kwargs):
        return rows

    def _fake_taifex(client, td, month):
        seen_months.append(month)
        return _F

    monkeypatch.setattr(live_source, "fetch_txo_settlements", _fake_txo)
    monkeypatch.setattr(live_source, "fetch_futures_settlement", _fake_taifex)
    surface = await build_live_surface(
        service, None, _TRADE_DATE, contract_month="202612W", futures_price=_F
    )
    assert surface["status"] == "success"
    assert surface["solved"] == len(rows)
    prov = surface["provenance"]
    assert prov["contract_month"] == "202612W"
    assert prov["expiry"] is None  # 多系列 → 無單一到期日
    assert prov["expiries"] == ["2026-12-23", "2026-12-30"]


async def test_build_live_surface_weekly_borrows_monthly_taifex(monkeypatch):
    # 週選 token 的 TAIFEX 標的價查詢用 YYYYMM 前綴（期貨為月選契約）。
    service = OptionsService()
    seen_months = []

    async def _fake_txo(*args, **kwargs):
        return _solvable_rows(strikes=(30000.0,), expiry=date(2026, 12, 23))

    def _fake_taifex(client, td, month):
        seen_months.append(month)
        return 30500.0

    monkeypatch.setattr(live_source, "fetch_txo_settlements", _fake_txo)
    monkeypatch.setattr(live_source, "fetch_futures_settlement", _fake_taifex)
    surface = await build_live_surface(service, None, _TRADE_DATE, contract_month="202612W4")
    assert surface["provenance"]["futures_price_source"] == "taifex"
    assert seen_months == ["202612"]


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


async def test_live_tool_weekly_token_passthrough(monkeypatch):
    # 週選 token 原樣下達 fetch；provenance 帶單一到期日。
    tools.configure(OptionsService(), client=None)
    seen = {}

    async def _fake_txo(trade_date_arg, contract_month, **kwargs):
        seen["contract_month"] = contract_month
        return _solvable_rows(strikes=(30000.0,), expiry=date(2027, 1, 27))

    monkeypatch.setattr(live_source, "fetch_txo_settlements", _fake_txo)
    monkeypatch.setattr(live_source, "fetch_futures_settlement", lambda c, td, cm: _F)
    result = await tools.options_iv_surface_live(trade_date="2026-12-18", contract_month="202701W4")
    assert result["status"] == "success"
    assert seen["contract_month"] == "202701W4"
    assert result["provenance"]["expiry"] == "2027-01-27"


async def test_live_tool_invalid_contract_token_returns_error():
    tools.configure(OptionsService(), client=None)
    result = await tools.options_iv_surface_live(trade_date="2026-12-18", contract_month="202701X")
    assert result["status"] == "error"
    assert "contract token" in result["error"]
