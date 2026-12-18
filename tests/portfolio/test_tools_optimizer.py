"""§2B portfolio_optimize — tool 層測試（fake service，照 test_talib_tools.py 模式）。

契約：payload {"status": "success", ...}；service raise → {"status": "error", "error": str}。
"""

import pytest

from bawan.portfolio import tools


class _StubOptimizerService:
    def __init__(self, result=None, raise_on=None):
        self.result = result or {
            "objective": "max_sharpe",
            "weights": {"AAAA": 0.5, "BBBB": 0.5},
            "diagnostics": {
                "expected_return": 0.2,
                "volatility": 0.15,
                "sharpe_ratio": 1.3,
            },
            "resolved_tickers": ["AAAA", "BBBB"],
            "window": {"start": None, "end": None},
        }
        self.raise_on = raise_on
        self.calls: list[dict] = []

    async def optimize_portfolio(self, **kwargs):
        self.calls.append(kwargs)
        if self.raise_on is not None:
            raise self.raise_on
        return self.result


@pytest.fixture(autouse=True)
def _reset_service():
    yield
    tools.configure(None)


async def test_portfolio_optimize_success_payload():
    stub = _StubOptimizerService()
    tools.configure(stub)
    payload = await tools.portfolio_optimize(tickers=["AAAA", "BBBB"])
    assert payload["status"] == "success"
    assert payload["objective"] == "max_sharpe"
    assert payload["weights"] == {"AAAA": 0.5, "BBBB": 0.5}


async def test_portfolio_optimize_error_payload():
    stub = _StubOptimizerService(raise_on=ValueError("boom"))
    tools.configure(stub)
    payload = await tools.portfolio_optimize(tickers=["AAAA", "BBBB"])
    assert payload == {"status": "error", "error": "boom"}


async def test_portfolio_optimize_passes_kwargs_to_service():
    stub = _StubOptimizerService()
    tools.configure(stub)
    await tools.portfolio_optimize(
        tickers=["AAAA", "BBBB"],
        objective="hrp",
        start_date="2024-01-01",
        end_date="2024-12-31",
        risk_free_rate=0.02,
    )
    assert len(stub.calls) == 1
    call = stub.calls[0]
    assert call["tickers"] == ["AAAA", "BBBB"]
    assert call["objective"] == "hrp"
    assert call["start_date"] == "2024-01-01"
    assert call["end_date"] == "2024-12-31"
    assert call["risk_free_rate"] == 0.02
