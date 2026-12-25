---
id: bawan.platform.llm
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: LLM Settings
sources:
  - path: bawan-mcp/bawan/platform/llm.py
    startLine: 108
    endLine: 110
    digest: sha256:36fec56af81abf700bf51c44f2a5b5f8d1df65ce5937cc0c9637416a8d4358d6
    certainty: static
  - path: bawan-mcp/bawan/platform/llm.py
    startLine: 118
    endLine: 182
    digest: sha256:a6b7e88b70a4d3749fd435db21dec5c70e51e96ce70a33a7861f8bd2f2e23d0a
    certainty: static
  - path: bawan-mcp/bawan/platform/llm.py
    startLine: 82
    endLine: 104
    digest: sha256:d0dcd7e5366ff86f6fb8752eb9727e45abeadcfa6cbcea6d1178f5df14934696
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
---

THE LLM SETTINGS ACCESSOR SHALL return the process-wide cached LLMSettings singleton, building it from the environment on first use only; WHEN a chat model is requested, THE LLM FACTORY SHALL raise a ValueError naming the valid providers when none is configured, lazily import the provider package so the platform stays importable without langchain (raising a clear ImportError naming the research extra when missing), build ChatAnthropic for the anthropic provider and ChatOpenAI for openai, openai_compatible, and openrouter, and forward an explicitly configured temperature through extra_body so SDK validation cannot drop it while omitting it entirely when unset so the provider default applies; THE LLM SETTINGS SHALL fail construction whenever a provider is configured without LLM_API_KEY or LLM_MODEL, SHALL require LLM_BASE_URL for the openai_compatible provider, and SHALL default the OpenRouter provider's base URL to the canonical OpenRouter endpoint.

Derives from maverick.platform.llm.get-llm-settings, maverick.platform.llm.get-llm, maverick.platform.llm.validate-configured-provider