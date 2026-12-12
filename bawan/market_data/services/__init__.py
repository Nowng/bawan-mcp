"""Non-tool domain services for the market-data domain (P2a C1/C2).

These are pure helpers consumed by tool modules; they carry no ``register_tools`` and are never
discovered as MCP tools (``discover_tool_modules`` only lists top-level ``bawan/<domain>/``
packages, and these modules expose no tool registration).
"""
