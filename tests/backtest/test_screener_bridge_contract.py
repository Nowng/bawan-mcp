"""§P1-Task4 backtesting_from_screener 工具殼契約：註冊名、read-only annotation、錯誤契約（dict 不 raise）。

工具殼為 async（编排层），故測試亦 async（pytest asyncio_mode=auto）。
Happy path 以 stub services 驅動（不碰真實 DB/API）。
"""

from types import SimpleNamespace

from bawan.backtest import tools
from bawan.backtest.service_screener_bridge import configure_screening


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


class _StubScreeningService:
    def __init__(self, results):
        self._results = list(results)

    async def get_bullish(self, limit=None):
        return list(self._results)

    async def get_bearish(self, limit=None):
        return list(self._results)

    async def get_by_criteria(self, criteria, limit=None):
        return list(self._results)


class _StubBacktestService:
    def __init__(self):
        self.calls: list[dict] = []

    async def run_backtest(self, symbol, strategy="sma_cross", start_date=None, end_date=None, **params):
        self.calls.append(
            {"symbol": symbol, "strategy": strategy, "start_date": start_date, **params}
        )
        return SimpleNamespace(
            metrics=SimpleNamespace(
                total_return=0.05, sharpe_ratio=1.2, max_drawdown=-0.1,
                win_rate=0.6, total_trades=4,
            )
        )


def _results():
    return [SimpleNamespace(symbol="2330", date_analyzed="2026-12-24")]


def test_bridge_tool_registered_with_readonly_annotation():
    registrar = _FakeRegistrar()
    tools.register(registrar)
    assert "backtesting_from_screener" in registrar.tool_names
    ann = registrar.annotations["backtesting_from_screener"]
    assert ann["read_only_hint"] is True


async def test_bridge_tool_happy_path_delegates_to_services():
    configure_screening(_StubScreeningService(_results()))
    stub = _StubBacktestService()
    tools.configure(stub)
    result = await tools.backtesting_from_screener(
        screen="bullish", strategy="sma_cross", max_symbols=5
    )
    assert result["status"] == "success"
    assert result["universe"] == ["2330"]
    assert stub.calls == [{"symbol": "2330", "strategy": "sma_cross", "start_date": None}]


async def test_bridge_tool_error_contract_returns_dict_not_raise():
    configure_screening(None)  # seam unconfigured -> require_screening_service raises
    tools.configure(_StubBacktestService())
    result = await tools.backtesting_from_screener()
    assert result["status"] == "error"
    assert "configure_screening" in result["error"]
