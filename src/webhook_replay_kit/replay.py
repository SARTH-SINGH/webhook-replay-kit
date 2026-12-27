"""Replay a fixture against a local (by default) endpoint."""
from __future__ import annotations

import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from urllib.parse import urlparse

from .fixture import Fixture
from .providers import get_provider

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


@dataclass
class ReplayResult:
    attempt: int
    status: int | None
    elapsed_ms: float
    body_preview: str
    error: str = ""

    @property
    def ok(self) -> bool:
        return self.error == "" and self.status is not None


def is_local_url(url: str) -> bool:
    return (urlparse(url).hostname or "") in LOCAL_HOSTS


def replay(
    fixture: Fixture,
    url: str,
    *,
    secret: str | None = None,
    repeat: int = 1,
    timeout: float = 10.0,
    allow_remote: bool = False,
) -> list[ReplayResult]:
    if repeat < 1:
        raise ValueError("repeat must be >= 1")
    if not is_local_url(url) and not allow_remote:
        raise ValueError(
            "refusing to replay to a non-local URL without --allow-remote "
            f"(got host {urlparse(url).hostname!r})"
        )
    headers = dict(fixture.headers)
    headers.setdefault("Content-Type", fixture.content_type)
    if secret:
        provider = get_provider(fixture.provider)
        # Drop any stale signature, then re-sign the exact raw bytes.
        headers = {k: v for k, v in headers.items()
                   if k.lower() != provider.signature_header.lower()}
        headers[provider.signature_header] = provider.sign(secret, fixture.body)
    results: list[ReplayResult] = []
    for attempt in range(1, repeat + 1):
        request = urllib.request.Request(
            url, data=fixture.body, headers=headers, method=fixture.method
        )
        start = time.perf_counter()
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                status, payload = response.status, response.read()
            error = ""
        except urllib.error.HTTPError as exc:
            status, payload, error = exc.code, exc.read(), ""
        except Exception as exc:  # connection refused, timeout, DNS...
            status, payload, error = None, b"", f"{type(exc).__name__}: {exc}"
        elapsed = (time.perf_counter() - start) * 1000
        results.append(ReplayResult(
            attempt=attempt, status=status, elapsed_ms=round(elapsed, 1),
            body_preview=payload[:200].decode("utf-8", "replace"), error=error,
        ))
    return results
