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
    GET and POST are both served; every request is recorded on ``server.state["requests"]``
    as {"method", "path", "body": bytes, "headers"}. Localhost-only so the autouse
    ``block_network`` fixture permits it.
    """
    state = {"i": 0, "responses": list(responses), "requests": []}

    class Handler(BaseHTTPRequestHandler):
        def _serve(self, method):
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length else b""
            state["requests"].append({"method": method, "path": self.path, "body": body,
                                      "headers": dict(self.headers)})
            status, resp_body, ctype = state["responses"][min(state["i"], len(state["responses"]) - 1)]
            state["i"] += 1
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(resp_body)))
            self.end_headers()
            self.wfile.write(resp_body)

        def do_GET(self):
            self._serve("GET")

        def do_POST(self):
            self._serve("POST")

        def log_message(self, *args):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    srv.state = state
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield_base = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        yield yield_base, srv
    finally:
        srv.shutdown()
