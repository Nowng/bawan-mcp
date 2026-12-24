"""technical_detect_patterns 工具殼契約：註冊名、錯誤契約（dict 不 raise）、happy path。

價格 seam（裁示 3）：經 `service._market_data`（PriceHistoryAdapter，還原權息
adjusted bars）取 OHLCV；測試以 stub market_data 离线验证窗口默认值、大写栏位
renames、空 history、未知 pattern 與 service 失敗的錯誤契約。
"""

import asyncio
from datetime import date, timedelta

import pandas as pd
import pytest

from bawan.technical import ta_tools

pytestmark = pytest.mark.offline

# --- fixtures / helpers -----------------------------------------------------------------


def _ohlcv_frame(n: int = 6) -> pd.DataFrame:
    """大写栏位 Open/High/Low/Close/Volume＋DatetimeIndex（Adapter contract §3）。"""
    idx = pd.bdate_range("2024-06-03", periods=n)
    closes = [100.0 + i for i in range(n)]
    opens = [c - 0.5 for c in closes]
    return pd.DataFrame(
        {
            "Open": opens,
            "High": [o + 1.0 for o in opens],
            "Low": [min(o, c) - 0.25 for o, c in zip(opens, closes, strict=True)],
            "Close": closes,
            "Volume": [1_000_000] * n,
        },
        index=idx,
    )


class _StubMarketData:
    """PriceHistorySource 替身：记录调用参数、回传固定 frame（或 raise）。"""

    def __init__(self, df: pd.DataFrame | None = None, exc: Exception | None = None):
        self._df = df if df is not None else _ohlcv_frame()
        self._exc = exc
        self.calls: list[tuple[str, date, date]] = []

    async def get_price_history(self, symbol, start, end):
        self.calls.append((symbol, start, end))
        if self._exc is not None:
            raise self._exc
        return self._df


class _FakeService:
    """只带 _market_data seam 的 TechnicalService 替身（duck typing）。"""

    def __init__(self, market_data):
        self._market_data = market_data


@pytest.fixture()
def restore_service():
    original = ta_tools._service
    yield
    ta_tools._service = original


def _run(coro):
    return asyncio.run(coro)


# --- 註冊契約 ---------------------------------------------------------------------------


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


def test_patterns_tool_registered_readonly():
    registrar = _FakeRegistrar()
    ta_tools.register(registrar)
    assert "technical_detect_patterns" in registrar.tool_names
    ann = registrar.annotations["technical_detect_patterns"]
    assert ann["read_only_hint"] is True


def test_tool_in_tools_tuple():
    assert ta_tools.technical_detect_patterns in ta_tools._TOOLS


# --- happy path -------------------------------------------------------------------------


def test_happy_path_success_payload(restore_service):
    stub = _StubMarketData()
    ta_tools.configure(_FakeService(stub))
    payload = _run(
        ta_tools.technical_detect_patterns("2330", start_date="2024-06-03", end_date="2024-06-10")
    )
    assert payload["status"] == "success"
    assert payload["ticker"] == "2330"
    assert payload["candles_scanned"] == 6
    assert isinstance(payload["detections"], list)
    # 大写栏位经 rename 后进 detect（纯函数吃小写栏位）——窗口原样传递。
    symbol, start, end = stub.calls[0]
    assert symbol == "2330"
    assert start == date(2024, 6, 3) and end == date(2024, 6, 10)


def test_detections_contain_known_patterns(restore_service):
    # 构造一根 doji＋一根 marubozu，验证 detections 结构。
    idx = pd.bdate_range("2024-06-03", periods=3)
    frame = pd.DataFrame(
        {
            "Open": [100.0, 100.0, 100.0],
            "High": [105.0, 101.0, 104.1],
            "Low": [95.0, 99.0, 99.9],
            "Close": [100.5, 100.2, 104.0],
            "Volume": [1_000_000] * 3,
        },
        index=idx,
    )
    ta_tools.configure(_FakeService(_StubMarketData(frame)))
    payload = _run(ta_tools.technical_detect_patterns("2330", start_date="2024-06-03"))
    assert payload["status"] == "success"
    assert payload["candles_scanned"] == 3
    names = {d["pattern"] for d in payload["detections"]}
    assert "doji" in names and "marubozu" in names
    for d in payload["detections"]:
        assert set(d) == {"date", "pattern", "direction", "note"}
        assert d["direction"] in ("bullish", "bearish", "neutral")


# --- 窗口默认值（end＝今天、窗口 90 天） ----------------------------------------------------


def test_default_window_end_today_and_90_days(restore_service):
    stub = _StubMarketData()
    ta_tools.configure(_FakeService(stub))
    _run(ta_tools.technical_detect_patterns("2330"))
    _, start, end = stub.calls[0]
    assert end == date.today()
    assert start == end - timedelta(days=90)


def test_explicit_end_only_start_defaults_90_days(restore_service):
    stub = _StubMarketData()
    ta_tools.configure(_FakeService(stub))
    _run(ta_tools.technical_detect_patterns("2330", end_date="2024-06-28"))
    _, start, end = stub.calls[0]
    assert end == date(2024, 6, 28)
    assert start == date(2024, 3, 30)  # end − 90 天


# --- 错误契约 ---------------------------------------------------------------------------


def test_empty_history_returns_zero_candles(restore_service):
    empty = pd.DataFrame(columns=["Open", "High", "Low", "Close", "Volume"])
    ta_tools.configure(_FakeService(_StubMarketData(empty)))
    payload = _run(ta_tools.technical_detect_patterns("2330", start_date="2024-06-03"))
    assert payload["status"] == "success"
    assert payload["candles_scanned"] == 0
    assert payload["detections"] == []


def test_unknown_pattern_returns_error_dict(restore_service):
    ta_tools.configure(_FakeService(_StubMarketData()))
    payload = _run(
        ta_tools.technical_detect_patterns(
            "2330", start_date="2024-06-03", patterns=["not_a_pattern"]
        )
    )
    assert payload["status"] == "error"
    assert "not_a_pattern" in payload["error"]


def test_invalid_date_returns_error_dict(restore_service):
    ta_tools.configure(_FakeService(_StubMarketData()))
    payload = _run(ta_tools.technical_detect_patterns("2330", start_date="2024-13-99"))
    assert payload["status"] == "error"
    assert isinstance(payload["error"], str) and payload["error"]


def test_market_data_failure_returns_error_dict(restore_service):
    ta_tools.configure(_FakeService(_StubMarketData(exc=RuntimeError("boom"))))
    payload = _run(ta_tools.technical_detect_patterns("2330", start_date="2024-06-03"))
    assert payload["status"] == "error"
    assert "boom" in payload["error"]


def test_not_configured_returns_error_dict(restore_service):
    ta_tools._service = None
    payload = _run(ta_tools.technical_detect_patterns("2330", start_date="2024-06-03"))
    assert payload["status"] == "error"
    assert "configure" in payload["error"]
