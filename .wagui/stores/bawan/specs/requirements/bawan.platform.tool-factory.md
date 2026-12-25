---
id: bawan.platform.tool-factory
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Register company and list tools from specs
sources:
  - path: bawan-mcp/bawan/platform/factory.py
    startLine: 74
    endLine: 93
    digest: sha256:67e9941499e0d80ee8e85fc372c4b5b28ee8d3a0a07d195f00ce5bffc567f0c2
    certainty: static
  - path: bawan-mcp/bawan/platform/factory.py
    startLine: 96
    endLine: 126
    digest: sha256:02da0d4ac96a0ff20cd98f69c2c2b493125fc7fd6dba64d79c9ee544e1cc0194
    certainty: static
  - path: bawan-mcp/bawan/platform/factory.py
    startLine: 104
    endLine: 111
    digest: sha256:84cdf05b5dee3714b98337f331c8538d624ff400f7d1bf692726325e549513ff
    certainty: static
  - path: bawan-mcp/bawan/platform/factory.py
    startLine: 82
    endLine: 88
    digest: sha256:2ba5a47ff54a0bef0cec20df6827bd9200db07b06b11b4a77c057e24868b1791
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

WHEN given a company or list tool spec, THE BAWAN TOOL FACTORY SHALL register the matching MCP tool and return the registered function — a company lookup that fetches a company's row from the endpoint by stock code and returns either the 查無公司代號 message carrying the spec's empty_data_type or the row's properties formatted multiline, or a list tool whose signature is its schema (a name parameter only when the spec filters on a field) — wrapping both with code-aware API-error handling; WHEN rendering fetched rows, it SHALL return the 查無 message when there are no rows, otherwise optionally normalize every row, substring-filter on the spec's filter field when a name filter is given, and format the result with the spec's label, formatter, limit, and offset.

Derives from twsemcp.toolkit.factory.create-company-tool, twsemcp.toolkit.factory.create-list-tool, twsemcp.toolkit.factory.render, twsemcp.toolkit.factory.tool-fn