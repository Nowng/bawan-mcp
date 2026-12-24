"""MCP tool registry for bawan: data sources, source tags, and tool registration.

Ported from TWSEMCPServer/tools/__init__.py and adapted to bawan's domain-package layout.
Spec ids use ``bawan.marketdata`` (no underscore, id-regex) but Python packages use
``bawan.market_data`` (underscore); see design §5.2. In P1 there are no tool-domain packages
yet, so ``discover_tool_modules`` returns an empty list and ``register_all_tools`` tolerates
that (returns an empty ``RegisteredTools``).
"""

import importlib
import inspect
import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, Optional

from mcp.types import ToolAnnotations

if TYPE_CHECKING:
    from fastmcp import FastMCP

    from bawan.platform.api_client import TWSEAPIClient

logger = logging.getLogger(__name__)

# Every tool only reads public market data from a third-party site: it changes nothing, the same call
# can be repeated freely, and it reaches outside the server. Clients may use these hints to call tools
# without asking for confirmation, or in parallel.
# (MCP SDK v2 field names; on the wire they are readOnlyHint, destructiveHint, idempotentHint, openWorldHint.)
READ_ONLY = ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=True,
)

# The data provider(s) behind each tool-domain package, as tags. The longest matching module prefix
# applies. A deployment can serve a subset (show_only_sources). The names, in this order, open the
# server instructions.
SOURCES: dict[str, str] = {
    "twse": "證交所",  # OpenAPI, website rwd / exchangeReport, MIS quotes
    "tpex": "櫃買中心",
    "taifex": "期交所",
    "mops": "公開資訊觀測站",
    "tdcc": "集保結算所",
    "sitca": "投信投顧公會",
    "ndc": "國發會",
    "cbc": "中央銀行",
    # twei-merge macro feeds (bawan.macro): 內政部月度經濟指標、財政部關稅署進出口、
    # 金管會證期局市場估值快照 (data.gov.tw nid=104039/130035)
    "moi": "內政部",
    "mof": "財政部關稅署",
    "fsc": "金融監督管理委員會證券期貨局",
    # bawan.analyst: Yahoo Finance quoteSummary v10 第三方彙總法人預估（非官方交換資料）
    "yahoo": "Yahoo 奇摩股市（Yahoo Finance）",
}

# Maps bawan tool-domain package paths (Python module paths, underscore form) to the data sources
# their tools read. Longest dotted-prefix match in ``source_tags``. Per-domain source mapping is
# refined in P2/P3 as real tool-domain packages land.
SOURCE_TAGS: dict[str, frozenset[str]] = {
    "bawan.market_data": frozenset({"twse", "tpex"}),  # price series and snapshots of both markets
    "bawan.derivatives": frozenset({"taifex"}),
    "bawan.chips": frozenset(
        {"tdcc", "twse", "tpex", "mops"}
    ),  # 三大法人、融資融券、當沖、集保、內部人、OTC 法人
    "bawan.technical": frozenset(
        {"twse", "tpex"}
    ),  # computed from both markets' adjusted price series (R10)
    "bawan.screening": frozenset({"twse", "tpex"}),
    "bawan.backtest": frozenset({"twse", "tpex"}),
    "bawan.factor": frozenset(
        {"twse", "tpex"}
    ),  # 因子 IC/quantile/turnover，讀兩者價格序列算前視報酬
    "bawan.portfolio": frozenset({"twse", "tpex"}),
    "bawan.research": frozenset({"mops", "twse", "tpex", "sitca"}),
    # twei port: local SQLite cache of 7 official feeds — cbc/securities/bot→cbc, ndc→ndc,
    # mol→moi, customs→mof, stocks→fsc (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md)
    "bawan.macro": frozenset({"cbc", "ndc", "moi", "mof", "fsc"}),
    # §3D 排程器：行程內 cron infra——不讀任何外部資料源，空 tag 集合即為声明；
    # 無 tag 的工具不受 source visibility 過濾（registry.py:167 空 tags 不傳 kwarg）。
    "bawan.scheduler": frozenset(),
    # RD-Agent B1：實驗ledger網域——只讀寫本地 bawan.db，不讀任何外部資料源；
    # 空 tag 集合即為聲明（scheduler 先例 :72-74）。
    "bawan.research_loop": frozenset(),
    # 法人預估共識：Yahoo Finance quoteSummary 第三方彙總預估（僅yahoo一個來源）。
    "bawan.analyst": frozenset({"yahoo"}),
    # §3d 盤後日報编排：六節彙總 TWSE 法人/券資轉/大宗/指數/注意股＋MOPS 重大訊息；
    # tpex/tdcc declarative 涵蓋（裁示 9：全有全無隱藏語意一致）。
    "bawan.briefing": frozenset({"twse", "tpex", "tdcc", "mops"}),
}


def source_tags(module_path: str) -> frozenset[str]:
    """The source tags of a tool module (its longest prefix in ``SOURCE_TAGS``); a module without one is an error."""
    prefixes = [p for p in SOURCE_TAGS if module_path == p or module_path.startswith(p + ".")]
    if not prefixes:
        raise LookupError(
            f"{module_path} has no entry in registry.SOURCE_TAGS: say which source(s) its tools read"
        )
    return SOURCE_TAGS[max(prefixes, key=len)]


def enabled_sources(include: str = "", exclude: str = "") -> frozenset[str]:
    """The sources a deployment serves: ``include`` (comma-separated tags; empty = every source) minus ``exclude``.

    An unknown name is an error rather than ignored, since a typo would hide tools without a word.
    """

    def names(text: str) -> set:
        found = {name.strip().lower() for name in text.split(",") if name.strip()}
        unknown = found - set(SOURCES)
        if unknown:
            raise ValueError(
                f"unknown data source(s) {sorted(unknown)}; known sources: {', '.join(SOURCES)}"
            )
        return found

    served = frozenset((names(include) or set(SOURCES)) - names(exclude))
    if not served:
        raise ValueError("every data source is excluded: the server would have no tools")
    return served


def show_only_sources(mcp: "FastMCP", sources: frozenset[str]) -> None:
    """Hide what depends on sources outside ``sources``, with FastMCP's Visibility transform on tags.

    - A tool is hidden when any source it reads is off, since it could not answer in full
      (a research tool reading mops, twse and tpex). Calling a hidden tool fails as an unknown tool.
    - A prompt stays while any of its sources is on: a prompt walks through tools of several sources
      and is still useful with some of them. Its tags are the sources of the tools it names.
    - Untagged components are left alone.
    """
    hidden = set(SOURCES) - sources
    if not hidden:
        return
    mcp.disable(tags=hidden)
    mcp.enable(tags=set(sources), components={"prompt"})  # later Visibility marks win
    logger.info(f"Serving sources {sorted(sources)}; tools reading {sorted(hidden)} are hidden")


@dataclass
class RegisteredTools:
    """What ``register_all_tools`` registered."""

    tags: dict[str, frozenset[str]] = field(
        default_factory=dict
    )  # every tool's source tags, by name
    structured: set[str] = field(
        default_factory=set
    )  # tools with an output schema (platform.structured)

    @property
    def text_tools(self) -> frozenset[str]:
        """Tools that reply with text only."""
        return frozenset(self.tags) - self.structured


class ToolRegistrar:
    """The ``mcp`` every ``register_tools(mcp, client)`` receives: ``mcp.tool`` with server-wide defaults.

    Tool-domain packages only call ``mcp.tool`` (bare, with keywords, or ``mcp.tool(name=...)(fn)``),
    and this forwards each call to FastMCP, adding defaults that should hold for every tool:

    - ``output_schema=None`` for a tool whose return type is ``str``. FastMCP 4 would otherwise
      give it a ``{"result": string}`` output schema and send the text twice per call, in
      ``content`` and again in ``structuredContent``.
    - ``annotations=READ_ONLY``: every tool only reads.
    - ``tags``: the data source(s) of the registering module (``SOURCE_TAGS``).

    A keyword the tool passes itself always wins. ``registered``, when given, collects each tool's
    name, final tags and whether it passed an output schema (``register_all_tools`` returns it: the
    prompts take their tags from it, and the response cap leaves structured tools out).
    """

    def __init__(
        self,
        mcp: "FastMCP",
        tags: frozenset[str] = frozenset(),
        registered: RegisteredTools | None = None,
    ):
        self._mcp = mcp
        self._tags = tags
        self._registered = registered

    def tool(self, name_or_fn: Any = None, **kwargs: Any) -> Any:
        if callable(name_or_fn):
            return self._register(name_or_fn, None, kwargs)
        return lambda fn: self._register(fn, name_or_fn, kwargs)

    def resource(self, *args: Any, **kwargs: Any) -> Any:
        """R4 passthrough: portfolio tools_journal/tools register resources via the registrar."""
        return self._mcp.resource(*args, **kwargs)

    def _register(self, fn: Callable[..., Any], name: str | None, kwargs: dict) -> Any:
        if inspect.signature(fn, eval_str=True).return_annotation is str:
            kwargs = {"output_schema": None, **kwargs}
        kwargs = {"annotations": READ_ONLY, **kwargs}
        if self._tags:
            kwargs = {"tags": set(self._tags), **kwargs}
        if name is not None:  # mcp.tool("custom_name")
            kwargs = {"name": name, **kwargs}
        if self._registered is not None:
            tool_name = kwargs.get("name") or fn.__name__
            self._registered.tags[tool_name] = frozenset(kwargs.get("tags") or ())
            if isinstance(kwargs.get("output_schema"), dict):
                self._registered.structured.add(tool_name)
        return self._mcp.tool(fn, **kwargs)


# Registration order is the tools/list order, and a client's regex tool search returns its matches in that
# order. OpenAPI pass-through packages are registered last so they no longer push the hand-written tools
# out of the first results. bawan has no OpenAPI pass-through tool packages in P1; this is populated in
# P2/P3 as they land.
OPENAPI_PACKAGES: tuple = ()


def _is_openapi_module(module_path: str) -> bool:
    return any(module_path == p or module_path.startswith(p + ".") for p in OPENAPI_PACKAGES)


# Packages under bawan/ that are infrastructure rather than tool domains, so discover_tool_modules skips them.
_INFRASTRUCTURE_PACKAGES = frozenset({"platform", "sources", "server", "prompts", "evals", "_meta"})


def discover_tool_modules() -> list[str]:
    """Dotted names of every bawan tool-domain package (``bawan/<domain>/``) in registration order:
    sorted, with the OpenAPI pass-through packages (``OPENAPI_PACKAGES``) after the rest.

    Infrastructure packages (platform, sources, server, prompts, evals) are not tool domains. In P1
    no tool-domain packages exist yet, so this returns an empty list.
    """
    bawan_package = Path(__file__).resolve().parent.parent  # Use absolute path → bawan/
    logger.info(f"Scanning tool domains in: {bawan_package}")
    if not bawan_package.is_dir():
        return []
    modules = [
        f"bawan.{d.name}"
        for d in bawan_package.iterdir()
        if d.is_dir()
        and (d / "__init__.py").exists()
        and d.name not in _INFRASTRUCTURE_PACKAGES
        and not d.name.startswith("_")
    ]
    return sorted(modules, key=lambda m: (_is_openapi_module(m), m))


def register_all_tools(mcp: "FastMCP", client: Optional["TWSEAPIClient"] = None) -> RegisteredTools:
    """Automatically discover and register all MCP tools from bawan tool-domain packages.

    Fails fast: a module that cannot be imported, lacks ``register_tools`` or raises while
    registering stops the server from starting. Logging and carrying on would start a server
    that silently lacks that module's tools.

    Modules register through a ``ToolRegistrar`` around ``mcp``, which applies the server-wide
    tool defaults and the module's source tags. Returns what was registered: every tool's tags by
    name and which tools return structured data.

    Args:
        mcp: FastMCP instance to register tools with
        client: TWSEAPIClient instance for dependency injection
    """
    modules = discover_tool_modules()
    logger.info(f"Total modules to register: {len(modules)}")

    registered = RegisteredTools()
    for module_path in modules:
        logger.info(f"Registering tools from: {module_path}")
        module = importlib.import_module(module_path)
        if not hasattr(module, "register_tools"):
            raise ImportError(
                f"Tool module {module_path} has no register_tools(mcp, client) function"
            )
        module.register_tools(
            ToolRegistrar(mcp, tags=source_tags(module_path), registered=registered), client
        )
    return registered


__all__ = [
    "OPENAPI_PACKAGES",
    "READ_ONLY",
    "SOURCES",
    "SOURCE_TAGS",
    "RegisteredTools",
    "ToolRegistrar",
    "discover_tool_modules",
    "enabled_sources",
    "register_all_tools",
    "show_only_sources",
    "source_tags",
]
