"""§3d post_market_briefing 盤後日報 unit tests（plan Task 3 step 1）。

裁示：orchestration 層直接呼叫 sources/*（不包現有同步 text 工具）；每 section 失敗
隔離（best-effort，同步 requests 无法被取消→超时放弃等待）；未发布→note
"not_yet_published" 不算 error；默认日＝最近交易日不回退；前三強聚合在 briefing 内新写。

全部以 fake client＋monkeypatch source 函式驅動，不打真實 API。
"""

from datetime import date, timedelta

import pytest

from bawan.briefing import service as svc
from bawan.briefing.service import BriefingService
from bawan.sources.institutional import FlowDay, InstitutionalFlow, Trades
from bawan.sources.mops.major_news import Announcement
from bawan.sources.twse.bfiauu import BlockTrade, BlockTradeDay
from bawan.sources.twse.mi_margn import CreditTotal, MarginDay
from bawan.sources.twse.twt93u import (
    LendingSale,
    ShortSale,
    ShortSaleLendingDay,
    ShortSaleLendingRow,
)
from bawan.sources.twse.twtasu import ShortLendingSale, ShortLendingSaleDay

TODAY = date(2026, 12, 24)
LATEST = "20261224"


# --- fakes ------------------------------------------------------------------


class FakeClient:
    """TWSEAPIClient seam：記錄呼叫、回預置資料；不支援的 fetch 路徑直接 raise。"""

    def __init__(self, market_rows=None, endpoints=None):
        self.market_calls = []
        self.endpoint_calls = []
        self._market_rows = market_rows if market_rows is not None else []
        self._endpoints = endpoints or {}

    def fetch_latest_market_data(self, endpoint, count=None, **kwargs):
        self.market_calls.append((endpoint, count))
        return list(self._market_rows)

    def fetch_data(self, endpoint, **kwargs):
        self.endpoint_calls.append(endpoint)
        return list(self._endpoints.get(endpoint, []))


class FakeCalendar:
    """Callable seam（对齐 trading_calendar._trading_days 的 plain-callable 慣例）。"""

    def __init__(self, days):
        self._days = days

    def __call__(self, start, end):
        return [d for d in self._days if start <= d <= end]


def _flow(code, name, foreign=0, trust=0, dealer=0):
    def _t(net):
        return Trades(buy=None, sell=None, net=net)

    return InstitutionalFlow(
        code=code, name=name, foreign=_t(foreign), foreign_ex_dealer=None,
        foreign_dealer=None, trust=_t(trust), dealer=_t(dealer), dealer_self=None,
        dealer_hedge=None, total_net=foreign + trust + dealer,
    )


SAMPLE_DAY = FlowDay(
    date=LATEST,
    title="三大法人買賣超",
    flows=[
        _flow("2330", "台積電", foreign=50_000, trust=10_000, dealer=-5_000),
        _flow("2317", "鴻海", foreign=-30_000, trust=5_000, dealer=2_000),
        _flow("2454", "聯發科", foreign=8_000, trust=-2_000, dealer=1_000),
        _flow("2303", "聯電", foreign=20_000, trust=-8_000, dealer=-2_000),
    ],
)

MARGIN_DAY = MarginDay(
    date=LATEST,
    totals=[CreditTotal(item="資貸", buy=100, sell=50, repaid=30, previous=200, today=220)],
    balances=[],
)
SSL_DAY = ShortSaleLendingDay(
    date=LATEST, title="券資轉", rows=[
        ShortSaleLendingRow(
            code="2330", name="台積電",
            short=ShortSale(previous=10, sold=5, bought=1, cash_returned=0, today=14, next_day_limit=None),
            lending=LendingSale(previous=100, sold=50, today=150),
            note="",
        ),
    ],
)
SLS_DAY = ShortLendingSaleDay(
    date=LATEST, title="借券賣出", sales=[
        ShortLendingSale(code="2330", name="台積電", short_volume=9, short_value=900,
                         lending_volume=4, lending_value=400),
    ],
)
BLOCK_DAY = BlockTradeDay(
    date=LATEST, title="大宗", trades=[
        BlockTrade(code="2330", name="台積電", kind="盤後定價", price=950.5, volume=5000,
                   value=4_752_500, settlement=""),
    ],
)
ANNOUNCEMENTS = [
    Announcement(code="2330", name="台積電", date="115/12/24", time="17:00:00",
                 subject="自結11月營收", link=None),
]
ATTENTION_ROWS = [
    {"Code": "2330", "Name": "台積電", "RecentlyMetAttentionSecuritiesCriteria": "注意標準A"},
    {"Code": "", "Name": "無代號列", "RecentlyMetAttentionSecuritiesCriteria": "x"},
]
NOTICE_ROWS = [{"Code": "2603", "Name": "長榮", "NoticeDate": "1151224"}]
FRMSA_ROWS = [{"指数": "發行量加權股價指數", "收盘：股价指数": "28000.00"}]


_SOURCE_KEYS = {
    "t86_flows": "t86",
    "margin_balances": "margin",
    "short_sale_lending_balances": "ssl",
    "short_lending_sales": "sls",
    "block_trades": "block",
    "market_news": "news",
}


def _install_sources(monkeypatch, **overrides):
    """把 service 模块命名空间里的 source 函数全部换成预置假体；overrides 逐节替换。

    overrides 是 callable（可回傳 None／抛例外／睡慢）；一律包在記錄層裡，
    让 test 6 这类断言（overrides 下仍記錄呼叫日期）成立。
    """
    calls = {"t86": [], "margin": [], "ssl": [], "sls": [], "block": [], "news": []}
    values = {
        "t86_flows": SAMPLE_DAY,
        "margin_balances": MARGIN_DAY,
        "short_sale_lending_balances": SSL_DAY,
        "short_lending_sales": SLS_DAY,
        "block_trades": BLOCK_DAY,
        "market_news": ANNOUNCEMENTS,
    }
    for name, key in _SOURCE_KEYS.items():
        if name in overrides:
            override_fn = overrides[name]

            def fn(client, *args, _f=override_fn, _key=key, **kwargs):
                calls[_key].append(args[-1] if args else kwargs.get("date", ""))
                return _f(client, *args, **kwargs)
        else:
            value = values[name]

            def fn(client, *args, _key=key, _value=value, **kwargs):
                calls[_key].append(args[-1] if args else kwargs.get("date", ""))
                return _value
        monkeypatch.setattr(svc, name, fn)
    return calls


def _service(client=None, calendar=None, timeout=20.0):
    return BriefingService(
        client or FakeClient(market_rows=FRMSA_ROWS, endpoints={
            "/announcement/notetrans": ATTENTION_ROWS,
            "/announcement/notice": NOTICE_ROWS,
        }),
        calendar=calendar or FakeCalendar([TODAY - timedelta(days=i) for i in range(0, 4)]),
        timeout=timeout,
    )


# --- 1. 六 section 組裝 -------------------------------------------------------


async def test_all_six_sections_assembled(monkeypatch):
    _install_sources(monkeypatch)
    result = await _service().build_briefing()
    assert result["status"] == "success"
    assert result["date"] == LATEST
    assert set(result["sections"]) == {
        "market_overview", "institutional", "credit", "block_trades", "news", "movers",
    }
    for section in result["sections"].values():
        assert section["status"] == "success"
        assert section.get("note") is None


# --- 2. 單節失敗隔離 ----------------------------------------------------------


async def test_section_error_isolated(monkeypatch):
    _install_sources(monkeypatch, t86_flows=lambda client, *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    result = await _service().build_briefing(date=LATEST)
    assert result["status"] == "success"  # 顶层恒 success（裁示：部分失败模式）
    assert result["sections"]["institutional"]["status"] == "error"
    assert "boom" in result["sections"]["institutional"]["error"]
    assert result["sections"]["news"]["status"] == "success"


# --- 3. 單節超時（best-effort：放弃等待，不拖垮整體） -------------------------


async def test_section_timeout_abandoned(monkeypatch):
    import time

    def _slow(client, *a, **k):
        time.sleep(0.3)
        return None

    _install_sources(monkeypatch, t86_flows=_slow)
    result = await _service(timeout=0.05).build_briefing(date=LATEST)
    assert result["status"] == "success"
    section = result["sections"]["institutional"]
    assert section["status"] == "error"
    assert "逾時" in section["error"] or "timeout" in section["error"].lower()
    assert result["sections"]["news"]["status"] == "success"


# --- 4. 未发布不算 error ------------------------------------------------------


@pytest.mark.parametrize(
    "override,section",
    [
        ({"t86_flows": lambda client, *a, **k: None}, "institutional"),
        ({"block_trades": lambda client, *a, **k: BlockTradeDay(date=LATEST, title="t", trades=[])},
         "block_trades"),
        ({"market_news": lambda client, *a, **k: []}, "news"),
    ],
)
async def test_not_yet_published_is_not_error(monkeypatch, override, section):
    _install_sources(monkeypatch, **override)
    result = await _service().build_briefing(date=LATEST)
    assert result["sections"][section] == {
        "status": "success", "data": None, "note": "not_yet_published",
    }


# --- 5. focus 過濾：只跑選中節 ------------------------------------------------


async def test_focus_runs_only_selected_sections(monkeypatch):
    calls = _install_sources(monkeypatch)
    result = await _service().build_briefing(date=LATEST, focus=["institutional", "news"])
    assert set(result["sections"]) == {"institutional", "news"}
    assert calls["t86"] and calls["news"]
    assert calls["block"] == [] and calls["sls"] == []


async def test_unknown_focus_section_rejected(monkeypatch):
    _install_sources(monkeypatch)
    with pytest.raises(ValueError):
        await _service().build_briefing(date=LATEST, focus=["no_such_section"])


# --- 6. 默认日＝最近交易日、不回退 --------------------------------------------


async def test_default_date_is_latest_trading_day_without_fallback(monkeypatch):
    calls = _install_sources(monkeypatch, t86_flows=lambda client, *a, **k: None)
    result = await _service().build_briefing()  # date=None
    assert result["date"] == LATEST
    assert calls["t86"] == [LATEST]  # 只查最近日，未回退较早日期
    assert result["sections"]["institutional"]["note"] == "not_yet_published"


async def test_explicit_date_passed_through(monkeypatch):
    calls = _install_sources(monkeypatch)
    result = await _service().build_briefing(date="2026-12-23")
    assert result["date"] == "20261223"
    assert calls["t86"] == ["20261223"]


# --- 7. 前三強聚合（手算小樣本） ------------------------------------------------


def test_institutional_aggregation_hand_computed():
    summary = svc.summarize_institutional(SAMPLE_DAY)
    assert summary["totals"] == {
        "foreign": 48_000,   # 50000 - 30000 + 8000 + 20000
        "trust": 5_000,      # 10000 + 5000 - 2000 - 8000
        "dealer": -4_000,    # -5000 + 2000 + 1000 - 2000
        "total": 49_000,
    }
    top3 = summary["top3"]
    assert [t["code"] for t in top3] == ["2330", "2303", "2454"]  # total_net 55000/10000/7000
    assert top3[0]["name"] == "台積電"


def test_credit_aggregation_hand_computed():
    summary = svc.summarize_credit(MARGIN_DAY, SSL_DAY, SLS_DAY)
    assert summary["margin_totals"][0]["today"] == 220
    assert summary["short_sale_lending"]["short_today"] == 14
    assert summary["short_sale_lending"]["lending_today"] == 150
    assert summary["short_lending_sales"]["short_volume"] == 9
    assert summary["short_lending_sales"]["lending_value"] == 400


# --- 8. 聚合纯函数边案例 --------------------------------------------------------


def test_summarize_institutional_empty_flows():
    summary = svc.summarize_institutional(FlowDay(date=LATEST, title="t", flows=[]))
    assert summary["totals"] == {"foreign": 0, "trust": 0, "dealer": 0, "total": 0}
    assert summary["top3"] == []


def test_summarize_credit_all_none_is_none():
    assert svc.summarize_credit(None, None, None) is None
