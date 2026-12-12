"""Market-data tool domain (P2a): OHLCV/price series, realtime quotes, indices, fundamentals,
macro, ETF, calendar (design §5.2).

Tool modules (``company/``, ``history/``, ``market/``, ``otc/``, ``mops/``, ``etf/``, ``macro/``,
``trading/``, ``realtime/``) register MCP tools through :func:`register_tools`; the ``services/``
sub-package holds non-tool domain helpers (market snapshot, price series) that those tools consume.

As of P2a C1/C2 this domain ships its services but no tool modules yet, so ``register_tools``
registers nothing for now — the D tasks (D1–D10) add tool modules and extend it. The function must
exist regardless: ``register_all_tools`` discovers every ``bawan/<domain>/`` package and fails fast
if one lacks ``register_tools``.
"""

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..platform.api_client import TWSEAPIClient
    from ..platform.registry import ToolRegistrar


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the market-data domain's MCP tools.

    P2a C1/C2 land the domain services (``services.market_snapshot``, ``services.price_series``)
    first; each tool module registers here as the D tasks (D1–D10) land it. Until then no tools are
    registered, but the entry point exists so ``register_all_tools`` — which requires every discovered
    domain package to expose ``register_tools`` — does not fail fast on this domain.
    """
    # D tasks extend this, e.g.:
    #   from . import company, history, market, otc, mops, etf, macro, trading, realtime
    #   company.register_tools(registrar, client)
    #   history.register_tools(registrar, client)
    #   ...
    return
