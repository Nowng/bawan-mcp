"""MCP server skeleton for bawan: assembly, /health, and the app entrypoint.

P1 SKELETON: ``build_server`` constructs a FastMCP, registers tools, and mounts ``/health``.
The full domain/settings/cache wiring (instructions, ArgumentErrorsInChinese middleware,
response_limit, show_only_sources, DI-root client) is P2+/P3 — the fidelity trace marks
server-assembly PARTIAL here. ``/health`` calls no upstream, so a source that is down does not
mark the container unhealthy.
"""

import logging

from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import PlainTextResponse

from bawan.platform.registry import register_all_tools

logger = logging.getLogger(__name__)


def build_server() -> FastMCP:
    """Construct the bawan MCP server (P1 skeleton).

    Registers all discovered tool-domain packages (none in P1, so this is a no-op tool-wise)
    and mounts the ``/health`` custom route. P2+ adds server instructions, the
    ``ArgumentErrorsInChinese`` middleware, the response cap, source visibility, and the DI-root
    ``TWSEAPIClient``; see the implementation design §7 (server-assembly PARTIAL in P1).
    """
    mcp = FastMCP("bawan")
    register_all_tools(mcp)

    @mcp.custom_route("/health", methods=["GET"])
    async def health(request: Request) -> PlainTextResponse:
        return PlainTextResponse("ok")

    return mcp


__all__ = ["build_server"]