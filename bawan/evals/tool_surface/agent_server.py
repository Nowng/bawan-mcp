"""The MCP server behind the `bawan-eval-client` subagent.

Claude Code starts this for each subagent (an inline `mcpServers` entry in the
agent file) and stops it when the subagent finishes. It reads the current case
from the pointer file, seeds a fresh SQLite database for that case's data state
under $TMPDIR, and then replaces itself with the bawan stdio server. The
server gets only PATH, HOME, and its database paths, and its working directory
is outside the repository, so it never loads the repository's `.env`.
"""
# P4d port: verbatim from maverick-mcp/evals/tool_surface/agent_server.py
# (spec node bawan.evals.agent-server).
# Import adaptations per bawan/p4-porting-contract.md §1; all other lines identical.

import json
import os
import sys
import tempfile
from collections.abc import Mapping
from pathlib import Path

HERE = Path(__file__).resolve().parent
POINTER = HERE / ".agent_case.json"


def _server_environ() -> dict[str, str]:
    return {name: os.environ[name] for name in ("PATH", "HOME") if name in os.environ}


def server_env(
    environ: Mapping[str, str], database: Path, cache: Path
) -> dict[str, str]:
    """The bawan server's env: PATH, HOME, and the case's SQLite files."""
    env = {name: environ[name] for name in ("PATH", "HOME") if name in environ}
    env["DATABASE_URL"] = f"sqlite:///{database}"
    env["CACHE_SQLITE_PATH"] = str(cache)
    return env


def main() -> None:
    case = json.loads(POINTER.read_text())
    # Resolve $TMPDIR now: clearing the environment below removes it.
    scratch_root = tempfile.gettempdir()
    # Drop every inherited variable (API keys, Redis settings) before any
    # bawan import can read them.
    kept = _server_environ()
    os.environ.clear()
    os.environ.update(kept)

    from bawan.evals.tool_surface import seed

    scratch = Path(
        tempfile.mkdtemp(prefix="maverick-agent-eval-", dir=scratch_root)
    ).resolve()
    database = seed.build(case["data_state"], scratch / f"{case['data_state']}.db")
    env = server_env(kept, database, scratch / "cache.db")
    print(
        f"agent_server: case {case['id']} ({case['data_state']}) using {scratch}",
        file=sys.stderr,
        flush=True,
    )
    os.chdir(scratch)
    os.execve(
        sys.executable,
        [sys.executable, "-m", "bawan.platform.app", "--transport", "stdio"],
        env,
    )


if __name__ == "__main__":
    main()
