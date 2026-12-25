---
id: bawan.evals.agent-trace
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Agent Trace
sources:
  - path: bawan-mcp/bawan/evals/tool_surface/agent_trace.py
    startLine: 46
    endLine: 138
    digest: sha256:2f560d0c84c1120b82c8b11d2ad892b82b5d304f5dd2524d725a28d7c29cd101
    certainty: static
  - path: bawan-mcp/bawan/evals/tool_surface/agent_trace.py
    startLine: 162
    endLine: 195
    digest: sha256:25bfe9692c1b1cb837eda59bb8f3215a67f7b0882a0c221b160a4465ff1d7914
    certainty: static
  - path: bawan-mcp/bawan/evals/tool_surface/agent_trace.py
    startLine: 141
    endLine: 151
    digest: sha256:db0f0fc9fe9333098366715f19c4dadeb75fd95a9719de0e986d21bfc0465469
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
  - at: 2026-12-19
    by: agent
    action: note
    note: Fidelity spot-check 2026-12-19（seeded stratified sample，seed
      bawan:2026-12-19）判 **drift**：body 宣稱 leakage-check 前綴為
      "mcp__bawan__"/"mcp__bawan__research_"，但引用的 agent_trace.py:24-28 為
      SERVER_NAME="maverick"、TOOL_PREFIX="mcp__maverick__"、EXCLUDED_PREFIX="research_"，bawan
      自家 port（bawan-mcp/bawan/evals/tool_surface/agent_trace.py:26-27）同樣保留
      maverick 命名，bawan-mcp 全庫無 "mcp__bawan__" 字樣。依 spec 實作者會把每支合法呼叫標為 stray（恒
      exit 1）。建議：body 修正為 mcp__maverick__ 前綴（與程式碼一致）；若意圖是 bawan
      改名則屬代码變更、需另立裁決。待人工裁決。報告：bawan/fidelity-spotcheck-2026-12-19.md。
  - at: 2026-12-19
    by: agent
    action: note
    note: placeholder
  - at: 2026-12-19
    by: agent
    action: note
    note: Drift 已Resolution（用戶裁決 2026-12-19：「要全部改名為 bawan」）：bawan-mcp commit 65f552e
      已將 evals 域品牌字串全部改名——SERVER_NAME="bawan"、TOOL_PREFIX="mcp__bawan__"、agent 檔
      bawan-eval-client.md、trace key bawan_git_sha、tempdir prefix
      bawan-agent-eval-、server_version BawanTraceReview/1；p4-porting-contract.md
      §1 .brand-strings 條款同步更新。本節點 body 之 mcp__bawan__ 宣稱現在與 bawan port
      程式碼一致，drift 解除。前註 "placeholder" 為誤送，以本註為準。
---

WHEN parsed transcript lines are given with a case, system prompt, and git sha, THE TRACE BUILDER SHALL pair each tool_use block with its tool_result, treat the SubagentHandback message as the final answer (dropping any text after it), collect attachments as injected context, sum integer usage fields once per model response, compute duration from the first and last timestamps, and RETURN a trace dict marking result_subtype success or no_answer; ",2)[2] system prompt,
      git rev-parse HEAD, writes <run>/traces/<case-id>.json, prints summary,
      exit 1 on stray non-Bawan tools.'
  - at: 2026-12-12
    by: sensei
    action: transition
    note: human-approved queue confirmation (sensei via chat, 2026-12-12); fidelity
      spot-check 40/40 faithful before decision
---

WHEN run with --transcript, --cases, --case-id, and --run, THE TRACE BUILDER SHALL exit 2 if the transcript's first user message does not match the case query, read the system prompt from the agent file after its second '---', record the current git sha, build and write the trace to <run>/traces/<case-id>.json, print a one-line summary, and exit 1 when any non-Bawan tools were called; WHEN a trace is checked for setup leakage, THE TRACE BUILDER SHALL return the sorted names of tool calls that are not prefixed mcp__bawan__ or that start with mcp__bawan__research_, since research tools must never reach the subagent.

Derives from maverick.evals.tool-surface.agent-trace.build-trace, maverick.evals.tool-surface.agent-trace.main, maverick.evals.tool-surface.agent-trace.unexpected-tools