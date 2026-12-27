"""Redact secrets/PII from a fixture so it can be committed to a repo.

Redaction is best-effort, not a guarantee: always review the result
before committing. Original values are never included in the report.
"""
from __future__ import annotations

import copy
import json

from .fixture import Fixture

SENSITIVE_HEADERS = {
    "authorization", "cookie", "x-api-key", "api-key", "x-auth-token",
    "proxy-authorization",
}
SENSITIVE_FIELDS = {
    "password", "passwd", "secret", "token", "access_token", "refresh_token",
    "api_key", "apikey", "authorization", "email", "phone", "card",
    "card_number", "cvv", "ssn", "private_key",
}
REDACTED = "[REDACTED]"


def _redact_value(value):
    if isinstance(value, str):
        return REDACTED
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return 0
    if isinstance(value, list):
        return [_redact_value(v) for v in value]
    if isinstance(value, dict):
        return {k: _redact_value(v) for k, v in value.items()}
    return None


def _walk(node, fields: set[str], path: str, changed: list[str]):
    if isinstance(node, dict):
        for key in list(node):
            child = f"{path}.{key}" if path else key
            if key.lower() in fields:
                node[key] = _redact_value(node[key])
                changed.append(child)
            else:
                _walk(node[key], fields, child, changed)
    elif isinstance(node, list):
        for i, item in enumerate(node):
            _walk(item, fields, f"{path}[{i}]", changed)


def redact_fixture(fixture: Fixture, extra_fields: list[str] | None = None) -> Fixture:
    result = copy.deepcopy(fixture)
    changed: list[str] = []
    for name in list(result.headers):
        if name.lower() in SENSITIVE_HEADERS:
            result.headers[name] = REDACTED
            changed.append(f"header:{name}")
    fields = SENSITIVE_FIELDS | {f.lower() for f in (extra_fields or [])}
    try:
        data = json.loads(result.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        data = None
    if data is not None:
        _walk(data, fields, "", changed)
        if changed:
            result.body = json.dumps(data, separators=(",", ":")).encode()
    result.redactions = sorted(set(result.redactions) | set(changed))
    return result
