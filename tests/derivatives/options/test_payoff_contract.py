"""§3c options_compute_payoffs 工具殼契約：註冊名、錯誤契約（dict 不 raise）、happy path。

工具殼為同步（純計算、無 I/O），故測試亦同步；錯誤契約比照同域其他工具。
"""

from bawan.derivatives.options import tools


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


def test_payoff_tool_registered_with_readonly_annotations():
    registrar = _FakeRegistrar()
    tools.register(registrar)
    assert "options_compute_payoffs" in registrar.tool_names
    ann = registrar.annotations["options_compute_payoffs"]
    assert ann["read_only_hint"] is True
    assert ann["destructive_hint"] is False
    assert ann["idempotent_hint"] is True


def test_payoff_tool_happy_path_no_configure_needed():
    # 純計算工具：不走 _require_service，未 configure 亦可用。
    result = tools.options_compute_payoffs(
        [{"type": "call", "side": "long", "strike": 100.0, "expiry": "2027-01-20"}],
        underlying_price=100.0,
        price_grid=[90.0, 110.0],
    )
    assert "points" in result and len(result["points"]) == 2
    assert result["premium_source"] == "intrinsic"


def test_payoff_tool_error_contract_returns_dict():
    result = tools.options_compute_payoffs([], underlying_price=100.0)
    assert result["status"] == "error"
    assert isinstance(result["error"], str) and result["error"]


def test_payoff_tool_error_on_mixed_expiry():
    result = tools.options_compute_payoffs(
        [
            {"type": "call", "side": "long", "strike": 100.0, "expiry": "2027-01-20"},
            {"type": "put", "side": "long", "strike": 100.0, "expiry": "2027-02-17"},
        ],
        underlying_price=100.0,
    )
    assert result["status"] == "error"
    assert "expiry" in result["error"]
