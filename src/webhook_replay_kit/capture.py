"""Capture one webhook request on localhost and save it as a fixture."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, HTTPServer

from .fixture import Fixture


def capture_one(port: int = 8787, provider: str = "generic",
                event: str = "", timeout: float = 120.0) -> Fixture:
    captured: dict = {}

    class Handler(BaseHTTPRequestHandler):
        def _handle(self) -> None:
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length else b""
            captured["fixture"] = Fixture(
                provider=provider, event=event, method=self.command,
                path=self.path, headers=dict(self.headers.items()), body=body,
                content_type=self.headers.get("Content-Type", "application/json"),
            )
            payload = b'{"ok":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        do_POST = _handle
        do_PUT = _handle
        do_PATCH = _handle

        def log_message(self, *args) -> None:  # keep CLI output clean
            pass

    server = HTTPServer(("127.0.0.1", port), Handler)
    server.timeout = timeout
    try:
        server.handle_request()
    finally:
        server.server_close()
    if "fixture" not in captured:
        raise TimeoutError(f"no request captured on 127.0.0.1:{port} within {timeout}s")
    return captured["fixture"]
