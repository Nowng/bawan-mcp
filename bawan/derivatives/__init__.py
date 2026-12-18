"""Derivatives tool domain (P2b): TAIFEX (期交所) futures/options tools + options pricing (§3c).

Tool modules (``taifex/``) register MCP tools through :func:`register_tools`; the data
gateways they consume live in ``bawan/sources/taifex/`` (helpers, download, daily_report,
institutional, large_traders, put_call_ratio, ticks — ported in Task A1).

The ``options/`` subpackage (§3c) adds pure-computation Black-76 IV/Greeks/IV-surface
tools (options_implied_volatility, options_greeks, options_iv_surface) — no I/O, no
data-source dependency.

The function must exist regardless: ``register_all_tools`` discovers every
``bawan/<domain>/`` package and fails fast if one lacks ``register_tools``.
"""

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..platform.api_client import TWSEAPIClient
    from ..platform.registry import ToolRegistrar


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the derivatives domain's MCP tools.

    Delegates to each tool group. The entry point exists so ``register_all_tools`` — which
    requires every discovered domain package to expose ``register_tools`` — does not fail fast
    on this domain.
    """
    from . import options, taifex

    taifex.register_tools(registrar, client)
    options.register_tools(registrar, client)
