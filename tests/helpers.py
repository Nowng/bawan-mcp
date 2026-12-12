"""Test helpers shared across unit and contract tests."""

import contextlib
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


@contextlib.contextmanager
def scripted_server(*responses):
    """A 127.0.0.1 ThreadingHTTPServer that returns the given bodies in order.

    Each response is a tuple (status, body:bytes, content_type). Context manager
    yielding (base_url, server). The last response repeats once the sequence is
    exhausted, so a test can serve N distinct bodies then keep returning the Nth.
    Localhost-only so the autouse ``block_network`` fixture permits it.
    """
    state = {"i": 0, "responses": list(responses)}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            status, body, ctype = state["responses"][min(state["i"], len(state["responses"]) - 1)]
            state["i"] += 1
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield_base = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        yield yield_base, srv
    finally:
        srv.shutdown()