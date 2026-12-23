# Module TWSEMCPServer/tools

<a id="bawan.marketdata.other-tools"></a>
### bawan.marketdata.other-tools — Other Market Data Tools

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.other-tools.md
- citations:
- TWSEMCPServer/tools/other.py:21-28 (static) sha256:864b2ade0361f5ccc5ece8e3e62c382fdbbe22b1c99f0dc327c74b38e35b4602
- TWSEMCPServer/tools/other.py:32-45 (static) sha256:1f05beb9a84b7bc55b8e2db049385a65d946c5f39e1e21d7e9ca9729be32836a

WHEN a caller requests the central-depository bond interest-redemption data, THE BAWAN SERVER SHALL fetch the BFI61U exchange report and return a list response with the standard name, code, and starting-date columns, or report that no data exists; WHEN a caller requests the market holiday schedule, THE BAWAN SERVER SHALL fetch the holiday schedule endpoint and render each entry as a date, weekday, name, and description line, defaulting missing fields, or report that no data exists.

Derives from twsemcp.tools.other.get-central-depository-bond-redemption, twsemcp.tools.other.get-market-holiday-schedule

<a id="bawan.platform.tool-registry"></a>
### bawan.platform.tool-registry — Resolve sources and register every tool module

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.tool-registry.md
- citations:
- TWSEMCPServer/tools/__init__.py:68-83 (static) sha256:173b897539f37b5ff2415fc634f9708b3677d9b6013aee72ab1c13db47db3b98
- TWSEMCPServer/tools/__init__.py:190-217 (static) sha256:1bb08ca06b9189ed8bb2966b7d92243a6a58bd4ec626acdc0b00e9609f222951
- TWSEMCPServer/tools/__init__.py:144-157 (static) sha256:72a33afec40541096b3e0b2ee386cbea10e9b6fbe2fc63ba6b8139c7fb8b86fb
- TWSEMCPServer/tools/__init__.py:60-65 (static) sha256:b841a9f63d917b9fe2e21b97559a86c2a79a23e048b5ccb06abb13a7e4e98c50

WHEN the server registers its tools, THE BAWAN TOOL REGISTRY SHALL resolve the served sources from the include list (empty meaning every source) minus exclude — raising a ValueError if a name is unknown or the result is empty — discover every tool module and register each through a ToolRegistrar carrying the module's source tags (the SOURCE_TAGS entry of the longest matching module prefix, or a LookupError saying which sources its tools read if absent) and the shared registry, failing fast if a module cannot be imported, lacks register_tools, or raises while registering, and returning the record of every tool's tags and structured tools; the registrar defaults output_schema to None for str-returning tools so text is not sent twice, adds read-only annotations, applies the module's source tags, and forwards to FastMCP with any keyword the tool passes itself winning.

Derives from twsemcp.tools.enabled-sources, twsemcp.tools.register-all-tools, twsemcp.tools.register, twsemcp.tools.source-tags
