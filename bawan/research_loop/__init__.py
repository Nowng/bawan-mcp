"""Research-loop experiment ledger domain (RD-Agent B1 port).

Discovery entry mirrors the portfolio domain: `register_tools(registrar,
client)` is what `platform.registry.register_all_tools` calls for every
discovered `bawan/<domain>/` package. The `client` argument is accepted and
ignored -- this domain reads/writes only the local bawan.db, never an
external data source (hence the empty SOURCE_TAGS set).
"""
from typing import TYPE_CHECKING, Optional

from bawan.research_loop.service import LedgerService
from bawan.research_loop.tools import configure, register

if TYPE_CHECKING:
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.registry import ToolRegistrar

__all__ = ["LedgerService", "configure", "register", "register_tools"]


def register_tools(
    registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None
) -> None:
    """Discovery entry -- builds the ledger service and registers the tools."""
    from bawan.platform.config import get_platform_settings
    from bawan.platform.db import create_engine_from_settings

    from . import tools as research_loop_tools

    settings = get_platform_settings()
    engine = create_engine_from_settings(settings.database)
    research_loop_tools.configure(LedgerService(engine))
    research_loop_tools.register(registrar)
