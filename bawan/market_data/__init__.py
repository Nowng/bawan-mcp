"""Market-data tool domain (P2a): OHLCV/price series, realtime quotes, indices, fundamentals,
macro, ETF, calendar (design §5.2).

Tool modules (``company/``, ``history/``, ``market/``, ``otc/``, ``mops/``, ``etf/``, ``macro/``,
``trading/``, ``realtime/``) register MCP tools through :func:`register_tools`; the ``services/``
sub-package holds non-tool domain helpers (market snapshot, price series) that those tools consume.

As of P2a the C1/C2 services plus the ``company/`` (listing + custom), ``history/``,
``market/``, ``trading/``, ``mops/``, ``etf/``, ``realtime/`` and ``macro/`` tool groups
have landed; later Phase-D integration adds ``otc/`` and extends ``register_tools``. The function must exist regardless: ``register_all_tools`` discovers every
``bawan/<domain>/`` package and fails fast if one lacks ``register_tools``.
"""

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..platform.api_client import TWSEAPIClient
    from ..platform.registry import ToolRegistrar


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the market-data domain's MCP tools.

    Delegates to each tool group. The entry point exists so ``register_all_tools`` — which
    requires every discovered domain package to expose ``register_tools`` — does not fail fast
    on this domain.
    """
    from . import company, etf, history, macro, market, mops, realtime, trading

    company.register_tools(registrar, client)
    etf.register_tools(registrar, client)
    history.register_tools(registrar, client)
    macro.register_tools(registrar, client)
    market.register_tools(registrar, client)
    mops.register_tools(registrar, client)
    realtime.register_tools(registrar, client)
    trading.register_tools(registrar, client)
