"""Portable webhook fixture format (JSON, raw body as base64)."""
from __future__ import annotations

import base64
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

FORMAT_VERSION = 1


@dataclass
class Fixture:
    provider: str = "generic"
    event: str = ""
    method: str = "POST"
    path: str = "/webhook"
    headers: dict[str, str] = field(default_factory=dict)
    body: bytes = b""
    content_type: str = "application/json"
    captured_at: str = ""
    expected_status: int = 200
    redactions: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.captured_at:
            self.captured_at = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> dict:
        return {
            "webhook_replay_kit": FORMAT_VERSION,
            "provider": self.provider,
            "event": self.event,
            "method": self.method,
            "path": self.path,
            "headers": dict(self.headers),
            "body_base64": base64.b64encode(self.body).decode(),
            "content_type": self.content_type,
            "captured_at": self.captured_at,
            "expected_status": self.expected_status,
            "redactions": list(self.redactions),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Fixture":
        if data.get("webhook_replay_kit") != FORMAT_VERSION:
            raise ValueError("not a webhook-replay-kit v1 file")
        try:
            body = base64.b64decode(data["body_base64"], validate=True)
        except Exception as exc:
            raise ValueError(f"invalid body_base64: {exc}") from exc
        return cls(
            provider=str(data.get("provider", "generic")),
            event=str(data.get("event", "")),
            method=str(data.get("method", "POST")),
            path=str(data.get("path", "/webhook")),
            headers={str(k): str(v) for k, v in dict(data.get("headers", {})).items()},
            body=body,
            content_type=str(data.get("content_type", "application/json")),
            captured_at=str(data.get("captured_at", "")),
            expected_status=int(data.get("expected_status", 200)),
            redactions=[str(x) for x in data.get("redactions", [])],
        )

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "Fixture":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    def header(self, name: str) -> str | None:
        for key, value in self.headers.items():
            if key.lower() == name.lower():
                return value
        return None

    def set_header(self, name: str, value: str) -> None:
        for key in list(self.headers):
            if key.lower() == name.lower():
                del self.headers[key]
        self.headers[name] = value
