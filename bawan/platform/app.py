"""App entrypoint for bawan: argparse, dotenv loading, and ``main``.

bawan-original (the reference TWSEMCPServer/server.py assembles at module level with no
argparse/dotenv). P1 keeps ``load_env_file`` and ``parse_args`` public so tests can drive them
directly; ``main`` imports ``build_server`` from ``.server`` so the failure path is testable via
monkeypatch.
"""

import argparse
import logging
import sys
from typing import List, Optional

from dotenv import find_dotenv, load_dotenv

from bawan.platform.server import build_server

_DEFAULT_HTTP_HOST = "127.0.0.1"
_DEFAULT_HTTP_PORT = 8003


def load_env_file() -> None:
    """Load a ``.env`` file if present (no override of existing env; missing file is a no-op)."""
    path = find_dotenv(usecwd=True)
    if path:
        load_dotenv(path, override=False)


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse CLI arguments: transport (stdio|http), host, and port."""
    parser = argparse.ArgumentParser(prog="bawan", description="bawan MCP server")
    parser.add_argument("--transport", choices=("stdio", "http"), default="stdio",
                        help="MCP transport (default: stdio)")
    parser.add_argument("--host", default=_DEFAULT_HTTP_HOST,
                        help=f"HTTP bind host (default: {_DEFAULT_HTTP_HOST})")
    parser.add_argument("--port", type=int, default=_DEFAULT_HTTP_PORT,
                        help=f"HTTP bind port (default: {_DEFAULT_HTTP_PORT})")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> None:
    """Entry point: parse args, load env, build the server, and run it."""
    args = parse_args(argv)
    load_env_file()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

    try:
        mcp = build_server()
    except Exception as exc:
        logging.getLogger(__name__).error("server failed to start: %s", exc)
        print(f"bawan: server failed to start: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    if args.transport == "http":
        mcp.run(transport="http", host=args.host, port=args.port)
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()