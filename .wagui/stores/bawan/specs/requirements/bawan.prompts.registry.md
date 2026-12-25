---
id: bawan.prompts.registry
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Prompt Registry
sources:
  - path: bawan-mcp/bawan/prompts/__init__.py
    startLine: 36
    endLine: 43
    digest: sha256:01bff04a79cdbddedf544eac11bfc337c4d3c56ea3bb6304e119e99950ffb52b
    certainty: static
  - path: bawan-mcp/bawan/prompts/__init__.py
    startLine: 46
    endLine: 56
    digest: sha256:4351a0826fc2fe7218ae51f1ba8a697538780438029438f8e217201ee658dba6
    certainty: static
  - path: bawan-mcp/bawan/prompts/__init__.py
    startLine: 59
    endLine: 73
    digest: sha256:ede060060fc3b47867547874cbdd5ef2552b7dea9f6c94b1941eefe1236546ed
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

WHEN the prompt registry resolves a module's prompt, THE PROMPT REGISTRY SHALL return the single public function the module defines, and raise ImportError if the module does not define exactly one public function; WHEN a prompt's text names tools, THE PROMPT REGISTRY SHALL collect every get_xxx tool reference in it, union their source tags, and raise LookupError naming any referenced tool that is not registered; WHEN the server registers prompts after its tools, THE BAWAN SERVER SHALL register every discovered prompt module as an MCP prompt tagged with the sources of the tools its text names, failing fast if a module is broken or names an unregistered tool.

Derives from twsemcp.prompts.prompt-of, twsemcp.prompts.prompt-tags, twsemcp.prompts.register-all-prompts