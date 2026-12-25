---
id: bawan.platform.tool-registry
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Resolve sources and register every tool module
sources:
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 83
    endLine: 105
    digest: sha256:687ee565e8ae5c9141328ad21a75679446b24f74a9083982b0c02f86fb35d2d7
    certainty: static
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 160
    endLine: 209
    digest: sha256:c934659064a677d17bc469654f452f2b37f9c3237f2027ce229a8bab04ea4c88
    certainty: static
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 144
    endLine: 157
    digest: sha256:903a06795c82cde505949d440505ff2672caf0938f9d8c147fd9bbc634364207
    certainty: static
  - path: bawan-mcp/bawan/platform/registry.py
    startLine: 73
    endLine: 80
    digest: sha256:0b22ca4a593c70bbbfead59af3449b3c02e69a05bdf26f25209c07e8872ccbc1
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN the server registers its tools, THE BAWAN TOOL REGISTRY SHALL resolve the served sources from the include list (empty meaning every source) minus exclude — raising a ValueError if a name is unknown or the result is empty — discover every tool module and register each through a ToolRegistrar carrying the module's source tags (the SOURCE_TAGS entry of the longest matching module prefix, or a LookupError saying which sources its tools read if absent) and the shared registry, failing fast if a module cannot be imported, lacks register_tools, or raises while registering, and returning the record of every tool's tags and structured tools; the registrar defaults output_schema to None for str-returning tools so text is not sent twice, adds read-only annotations, applies the module's source tags, and forwards to FastMCP with any keyword the tool passes itself winning.

Derives from twsemcp.tools.enabled-sources, twsemcp.tools.register-all-tools, twsemcp.tools.register, twsemcp.tools.source-tags