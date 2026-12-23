# Module maverick-mcp/evals/tool_surface

<a id="bawan.evals.agent-server"></a>
### bawan.evals.agent-server — Agent Server

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.evals.agent-server.md
- citations:
- maverick-mcp/evals/tool_surface/agent_server.py:36-63 (static) sha256:73ac8973739e0a4d48cbbb524a1eb6a812c9032fa92e793f9890f85cdbda6aa5
- maverick-mcp/evals/tool_surface/agent_server.py:26-33 (static) sha256:cfa85a14a67ca63f3089a951db4cfe753fee442a0d4c5aadf39ec6f225a8b790

WHEN Claude Code starts the agent server for a subagent, THE AGENT SERVER SHALL read the current case from the pointer file, resolve $TMPDIR, clear every inherited environment variable, seed a fresh SQLite database for the case's data state in a scratch directory, chdir outside the repository, and replace itself with the Bawan stdio server via execve; WHEN the Bawan server is launched for an eval case, THE AGENT SERVER SHALL give it an environment containing only PATH, HOME, a DATABASE_URL pointing at the seeded case SQLite database, and CACHE_SQLITE_PATH pointing at the case's cache database.

Derives from maverick.evals.tool-surface.agent-server.main, maverick.evals.tool-surface.agent-server.server-env

<a id="bawan.evals.agent-trace"></a>
### bawan.evals.agent-trace — Agent Trace

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.evals.agent-trace.md
- citations:
- maverick-mcp/evals/tool_surface/agent_trace.py:43-135 (static) sha256:cba82de184a79a8b699f6099b87a6c37f51ca47a632e9c4c3bdd5b1b75f456a5
- maverick-mcp/evals/tool_surface/agent_trace.py:159-192 (static) sha256:dc8f29513181e786f2d6a4b1fca31ba667ee0afadfae6a8bf8bdfb2d7a3912e5
- maverick-mcp/evals/tool_surface/agent_trace.py:138-148 (static) sha256:a57c53776a590e83112527c3d9a076711b398ea0efec69af197bb8fb82979aa6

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

<a id="bawan.evals.jev"></a>
### bawan.evals.jev — Jev LLM Judge

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.evals.jev.md
- citations:
- maverick-mcp/evals/tool_surface/jev.py:70-81 (static) sha256:c0f06e63c4d79ae8a539d809b7344691595348f0568c77132f509f1e96309550
- maverick-mcp/evals/tool_surface/jev.py:97-147 (static) sha256:42e2776f0970d7bed99f4e835166bb9fdbfe07984aa7dd8c22634f7112a39ed1

WHEN a rendered trace state is submitted, THE JEV CLIENT SHALL POST it with the Bearer API key to the Typesafe systemone endpoint using the jev-latest model and the acts_on_a_guess question, raise on HTTP errors, and RETURN the parsed JSON response; WHEN run with --inputs and --out, THE JEV RUNNER SHALL exit 2 unless TYPESAFE_API_KEY is set in the repo .env, resume from an existing output document skipping already-judged traces, stop before any trace whose estimated tokens would pass the 1,000,000 input-token cap, ask Jev per trace mapping a yes probability of 0.5 or higher to Fail else Pass, save after every trace so an interrupted run loses nothing paid for, and record per-trace errors in the document.

Derives from maverick.evals.tool-surface.jev.ask, maverick.evals.tool-surface.jev.main

<a id="bawan.evals.judge"></a>
### bawan.evals.judge — Trace Judge

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.evals.judge.md
- citations:
- maverick-mcp/evals/tool_surface/judge.py:72-95 (static) sha256:9515fce62364935a20cfe0935253d883eeb4745798b493bea8cfd3c8cc136fb8
- maverick-mcp/evals/tool_surface/judge.py:135-164 (static) sha256:b642331b3179ea5b0590adce7a2fa62efc48da61dc894c434b83432b794b3c4a
- maverick-mcp/evals/tool_surface/judge.py:116-132 (static) sha256:9db6e9ab8abfc6a15f0e24d1f8ac8f143f070dcf7f922c751342e012b04746b6
- maverick-mcp/evals/tool_surface/judge.py:98-113 (static) sha256:80439ddeeaa2764f0fb8f2759a6ee73c11fefc7602a321b7b4e0deff39ff9705

WHEN reviewed runs are given with a mode name, THE JUDGE LOADER SHALL return the reviewed traces keyed by case id, each with its trace, run name, and label Fail when the mode's pattern grouping lists the trace under that mode else Pass, skip annotations whose verdict is not pass or fail, and RAISE ValueError when a case id appears in two runs so --run can be used to pick runs; WHEN run with the inputs or score command and a mode, THE JUDGE CLI SHALL select runs via --run or all reviewed runs, load labeled traces, leave the mode's few-shot examples out of scoring, then for inputs write one rendered input file per scored trace into --out, or for score parse --judgments and print the TPR/TNR score JSON with any invalid ids; WHEN labels and judge results are given, THE JUDGE SCORER SHALL score the intersection of labeled and judged ids and return the scored count, human pass and fail counts, true positive rate (judge Pass when the human says Pass), true negative rate (Fail when Fail), the false fail and false pass id lists, and the labeled ids missing results; WHEN a judgments mapping is given, THE JUDGE SCORER SHALL return each judged id's Pass or Fail verdict plus the sorted ids whose result is neither, accepting the bare id map or a saved result file that holds it under a judgments key.

Derives from maverick.evals.tool-surface.judge.load-labeled, maverick.evals.tool-surface.judge.main, maverick.evals.tool-surface.judge.score, maverick.evals.tool-surface.judge.verdicts

<a id="bawan.evals.seed"></a>
### bawan.evals.seed — Eval Case Database Seed

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.evals.seed.md
- citations:
- maverick-mcp/evals/tool_surface/seed.py:155-158 (static) sha256:10d98bef8c6dcbad760d6f8b0eceec3efc758097bc844485b2d234f0e4c5209c
- maverick-mcp/evals/tool_surface/seed.py:133-152 (static) sha256:f7b5df89d5e05b26cceb938ef79a3fec87abeac7fccd95128956f2856795c705

WHEN given a directory, THE SEEDER SHALL create it if missing and build each data state's database as <state>.db inside it, RETURNING the mapping of state name to database path; WHEN given a data state name and a file path, THE SEEDER SHALL reject unknown states, create the SQLite engine, ensure every domain's schema, write the fixture rows and service data for any state other than empty, dispose the engine even on failure, and RETURN the path.

Derives from maverick.evals.tool-surface.seed.build-all, maverick.evals.tool-surface.seed.build
