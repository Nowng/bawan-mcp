"""MCP server skeleton for bawan: assembly, /health, and the app entrypoint.

P1 SKELETON: ``build_server`` constructs a FastMCP, registers tools, and mounts ``/health``.
The full domain/settings/cache wiring (instructions, ArgumentErrorsInChinese middleware,
response_limit, show_only_sources, DI-root client) is P2+/P3 — the fidelity trace marks
server-assembly PARTIAL here. ``/health`` calls no upstream, so a source that is down does not
mark the container unhealthy.
"""

import importlib
import inspect
import logging

from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import PlainTextResponse

from bawan.platform.prompts import register as register_workflow_prompts
from bawan.platform.registry import register_all_tools
from bawan.prompts import TOOL_REFERENCE, discover_prompt_modules, prompt_of, prompt_tags

logger = logging.getLogger(__name__)


def build_server() -> FastMCP:
    """Construct the bawan MCP server (P1 skeleton).

    Registers all discovered tool-domain packages (none in P1, so this is a no-op tool-wise)
    and mounts the ``/health`` custom route. P2+ adds server instructions, the
    ``ArgumentErrorsInChinese`` middleware, the response cap, source visibility, and the DI-root
    ``TWSEAPIClient``; see the implementation design §7 (server-assembly PARTIAL in P1).
    """
    mcp = FastMCP("bawan")
    registered = register_all_tools(mcp)

    # P3d prompt wiring (impl-map R4; contract §4) — bawan's own assembly, not a port.
    # Order: tools → 9 prompt templates → 3 workflow prompts. The TWSE registry's prompt_tags
    # fails fast when a prompt names an unregistered tool; bawan instead tolerates the known
    # P2 coverage gap (impl-map R1: 13 referenced tools not yet ported) by deriving each
    # prompt's tags from its resolvable references only and warning once per module about the
    # missing names. When those tools land, the tags complete automatically on the next build.
    for module_path in discover_prompt_modules():
        module = importlib.import_module(module_path)
        source = inspect.getsource(module)
        try:
            tags = prompt_tags(source, registered.tags)
        except LookupError:
            named = sorted(set(TOOL_REFERENCE.findall(source)))
            resolvable = [name for name in named if name in registered.tags]
            missing = [name for name in named if name not in registered.tags]
            tags = (frozenset().union(*(registered.tags[name] for name in resolvable))
                    if resolvable else frozenset())
            if missing:
                logger.warning(f"{module_path}: prompt references tool(s) not registered yet "
                               f"(P2 gap, impl-map R1); tags derived from resolvable refs only: {missing}")
        mcp.prompt(prompt_of(module), tags=set(tags))

    register_workflow_prompts(mcp)

    @mcp.custom_route("/health", methods=["GET"])
    async def health(request: Request) -> PlainTextResponse:
        return PlainTextResponse("ok")

    return mcp


__all__ = ["build_server"]
