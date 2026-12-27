import json
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from webhook_replay_kit import Fixture, replay
from webhook_replay_kit.capture import capture_one
from webhook_replay_kit.cli import main
from webhook_replay_kit.providers import get_provider

SECRET = "test-secret-not-real"


class Handler(BaseHTTPRequestHandler):
    received = []
    seen_ids = set()

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length)
        Handler.received.append((dict(self.headers), body))
        event_id = json.loads(body).get("id")
        duplicate = event_id in Handler.seen_ids
        Handler.seen_ids.add(event_id)
        payload = json.dumps({"duplicate": duplicate}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


@pytest.fixture()
def server():
    Handler.received, Handler.seen_ids = [], set()
    srv = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{srv.server_port}/webhook"
    srv.shutdown()


def test_replay_exact_bytes_and_resign(server):
    body = b'{ "id": 7,  "event": "ping" }'  # odd spacing must survive
    fixture = Fixture(provider="github", body=body,
                      headers={"X-Hub-Signature-256": "sha256=stale"})
    results = replay(fixture, server, secret=SECRET, repeat=2)
    assert [r.status for r in results] == [200, 200]
    headers, received_body = Handler.received[0]
    assert received_body == body
    expected = get_provider("github").sign(SECRET, body)
    assert headers["X-Hub-Signature-256"] == expected
    # duplicate delivery: second response flags the duplicate id
    assert json.loads(Handler.received[1][1])["id"] == 7


def test_replay_refuses_remote_without_flag():
    with pytest.raises(ValueError, match="allow-remote"):
        replay(Fixture(body=b"{}"), "https://example.com/webhook")


def test_capture_one():
    result = {}

    def run():
        result["fixture"] = capture_one(port=0, provider="generic", timeout=10)

    # capture_one binds a fixed port; use a real free-ish port instead
    import socket
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    def run2():
        result["fixture"] = capture_one(port=port, provider="shopify",
                                        event="orders/create", timeout=10)

    thread = threading.Thread(target=run2, daemon=True)
    thread.start()
    import time
    for _ in range(50):
        try:
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/webhooks/orders",
                data=b'{"id": 1}', headers={"Content-Type": "application/json"},
                method="POST")
            with urllib.request.urlopen(req, timeout=2) as resp:
                assert resp.status == 200
            break
        except Exception:
            time.sleep(0.1)
    thread.join(timeout=10)
    fixture = result["fixture"]
    assert fixture.body == b'{"id": 1}'
    assert fixture.path == "/webhooks/orders"
    assert fixture.provider == "shopify"


def test_cli_create_verify_redact_replay(tmp_path, server, monkeypatch, capsys):
    monkeypatch.setenv("HOOK_SECRET", SECRET)
    out = tmp_path / "f.json"
    assert main(["create", "--provider", "github", "--event", "push",
                 "--body", '{"id": 9, "email": "a@b.example"}',
                 "--secret-env", "HOOK_SECRET", "--out", str(out)]) == 0
    assert main(["verify", str(out), "--secret-env", "HOOK_SECRET"]) == 0
    monkeypatch.setenv("HOOK_SECRET", "wrong")
    assert main(["verify", str(out), "--secret-env", "HOOK_SECRET"]) == 1
    monkeypatch.setenv("HOOK_SECRET", SECRET)

    safe = tmp_path / "safe.json"
    assert main(["redact", str(out), "--out", str(safe)]) == 0
    assert "a@b.example" not in safe.read_text()
    # redacted body no longer matches old signature; re-sign then verify
    assert main(["verify", str(safe), "--secret-env", "HOOK_SECRET"]) == 1
    assert main(["sign", str(safe), "--secret-env", "HOOK_SECRET"]) == 0
    assert main(["verify", str(safe), "--secret-env", "HOOK_SECRET"]) == 0

    assert main(["replay", str(safe), "--to", server,
                 "--secret-env", "HOOK_SECRET", "--repeat", "2",
                 "--expect-status", "200"]) == 0
    assert main(["replay", str(safe), "--to", server,
                 "--expect-status", "201"]) == 1
    assert main(["inspect", str(safe)]) == 0
    assert SECRET not in capsys.readouterr().out


def test_cli_errors(tmp_path):
    assert main(["verify", str(tmp_path / "missing.json"),
                 "--secret-env", "HOOK_SECRET"]) == 2
    bad = tmp_path / "bad.json"
    bad.write_text("not json")
    assert main(["inspect", str(bad)]) == 2
