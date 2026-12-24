"""bawan.analyst — 法人預估共識域（第三方彙總預估）。

資料來源：Yahoo Finance quoteSummary v10（bawan.sources.yahoo_analyst）。
工具：get_analyst_consensus（唯讀）。
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.registry import ToolRegistrar

logger = logging.getLogger(__name__)

__all__ = ["register_tools"]


def register_tools(registrar: ToolRegistrar, client: TWSEAPIClient | None = None) -> None:
    """Registry discovery entry point (bawan convention; factor precedent)."""
    from bawan.analyst import tools

    tools.register_tools(registrar, client)
