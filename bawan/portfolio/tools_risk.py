"""Risk-persistence MCP tool functions, split out of `tools.py` following
the `tools_journal.py` pattern: same layer in the layers contract
(colon-joined siblings, `tools : tools_journal : tools_risk`), own
`_service` global and `configure`/`_require_service` pair so the three
risk-persistence tools register without touching `tools.py`'s wiring.

New functionality (not a verbatim port): wraps the risk-persistence
methods on `PortfolioService` (`save_risk_snapshot`, `get_alert_history`,
`acknowledge_risk_alert`) added by the portfolio-risk-persistence plan.
"""

from datetime import date
from typing import TYPE_CHECKING, Any

from bawan.portfolio.service import PortfolioService

if TYPE_CHECKING:
    from bawan.platform.registry import ToolRegistrar

_service: PortfolioService | None = None


def configure(service: PortfolioService) -> None:
    global _service
    _service = service


def _require_service() -> PortfolioService:
    if _service is None:
        raise RuntimeError("portfolio.tools_risk: configure(service) was not called")
    return _service


_READ_ANNOTATIONS = {"read_only_hint": True}
_WRITE_ANNOTATIONS = {
    "read_only_hint": False,
    "destructive_hint": False,
    "idempotent_hint": False,
}


async def portfolio_risk_snapshot_save(portfolio_name: str = "default") -> dict[str, Any]:
    """Capture the current risk state as a persistent snapshot and upsert
    today's risk alerts (daily dedup applies)."""
    try:
        service = _require_service()
        result = await service.save_risk_snapshot("default", portfolio_name)
        return {"status": "success", **result.model_dump(mode="json")}
    except Exception as exc:  # noqa: BLE001 — any failure becomes {"status":"error"}
        return {"status": "error", "error": str(exc)}


async def portfolio_risk_alerts_list(
    unacked_only: bool = False,
    date_from: str | None = None,
    date_to: str | None = None,
    alert_type: str | None = None,
    severity: str | None = None,
    limit: int = 50,
    portfolio_name: str = "default",
) -> dict[str, Any]:
    """Query persisted risk alert history (newest first). `date_from` and
    `date_to` are ISO dates (YYYY-MM-DD)."""
    try:
        service = _require_service()
        result = await service.get_alert_history(
            "default",
            portfolio_name,
            alert_type=alert_type,
            severity=severity,
            date_from=date.fromisoformat(date_from) if date_from else None,
            date_to=date.fromisoformat(date_to) if date_to else None,
            unacked_only=unacked_only,
            limit=limit,
        )
        return {
            "status": "success",
            "alert_count": result.alert_count,
            "alerts": [record.model_dump(mode="json") for record in result.alerts],
        }
    except Exception as exc:  # noqa: BLE001 — any failure becomes {"status":"error"}
        return {"status": "error", "error": str(exc)}


async def portfolio_risk_alert_acknowledge(
    alert_id: str, acknowledged_by: str = "agent", portfolio_name: str = "default"
) -> dict[str, Any]:
    """Acknowledge one persisted risk alert row. A malformed `alert_id`
    surfaces as an error payload (the service layer lets `uuid.UUID` raise)."""
    try:
        service = _require_service()
        record = await service.acknowledge_risk_alert(
            "default", portfolio_name, alert_id, acknowledged_by
        )
        if record is None:
            return {"status": "error", "error": f"alert {alert_id} not found"}
        return {"status": "success", **record.model_dump(mode="json")}
    except Exception as exc:  # noqa: BLE001 — any failure becomes {"status":"error"}
        return {"status": "error", "error": str(exc)}


def register(registrar: "ToolRegistrar") -> None:
    """Register the three risk-persistence tools on `registrar`."""
    registrar.tool(name=portfolio_risk_snapshot_save.__name__, annotations=_WRITE_ANNOTATIONS)(
        portfolio_risk_snapshot_save
    )
    registrar.tool(name=portfolio_risk_alerts_list.__name__, annotations=_READ_ANNOTATIONS)(
        portfolio_risk_alerts_list
    )
    registrar.tool(name=portfolio_risk_alert_acknowledge.__name__, annotations=_WRITE_ANNOTATIONS)(
        portfolio_risk_alert_acknowledge
    )
