"""Market-data tool domain (P2a): OHLCV/price series, realtime quotes, indices, fundamentals,
macro, ETF, calendar (design §5.2).

Tool modules (``company/``, ``history/``, ``market/``, ``otc/``, ``mops/``, ``etf/``, ``macro/``,
``trading/``, ``realtime/``) register MCP tools through :func:`register_tools`; the ``services/``
sub-package holds non-tool domain helpers (market snapshot, price series) that those tools consume.

As of P2a the C1/C2 services plus the D1 ``company/`` tool group have landed; the remaining D tasks
(D2–D10) add the other tool groups and extend ``register_tools``. The function must exist regardless:
``register_all_tools`` discovers every ``bawan/<domain>/`` package and fails fast if one lacks
``register_tools``.
"""

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..platform.api_client import TWSEAPIClient
    from ..platform.registry import ToolRegistrar


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the market-data domain's MCP tools.

    Delegates to each tool group. As of P2a the C1/C2 services (``services.market_snapshot``,
    ``services.price_series``) and the D1 ``company`` group have landed; the remaining D tasks
    (D2–D10) add tool groups and extend this function. The entry point exists so
    ``register_all_tools`` — which requires every discovered domain package to expose
    ``register_tools`` — does not fail fast on this domain.
    """
    from . import company

    company.register_tools(registrar, client)
