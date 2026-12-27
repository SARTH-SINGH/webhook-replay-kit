import json

import pytest

from webhook_replay_kit import Fixture, redact_fixture


def make():
    body = json.dumps({
        "id": 42,
        "customer": {"email": "real.person@example.com", "name": "Real Person"},
        "payment": {"card_number": "4242424242424242", "amount": 9900},
        "api_key": "sk-live-should-never-appear",
    }).encode()
    return Fixture(provider="shopify", event="orders/create", body=body,
                   headers={"Authorization": "Bearer abc123",
                            "X-Shopify-Topic": "orders/create"})


def test_roundtrip(tmp_path):
    f = make()
    path = tmp_path / "f.json"
    f.save(path)
    loaded = Fixture.load(path)
    assert loaded.body == f.body
    assert loaded.provider == "shopify"
    assert loaded.header("x-shopify-topic") == "orders/create"


def test_invalid_fixture_rejected():
    with pytest.raises(ValueError):
        Fixture.from_dict({"webhook_replay_kit": 99})
    with pytest.raises(ValueError):
        Fixture.from_dict({"webhook_replay_kit": 1, "body_base64": "!!!not-base64!!!"})


def test_redaction_removes_secrets_and_pii():
    redacted = redact_fixture(make())
    text = redacted.body.decode() + json.dumps(redacted.headers)
    for leaked in ["real.person@example.com", "4242424242424242",
                   "sk-live-should-never-appear", "Bearer abc123"]:
        assert leaked not in text
    data = json.loads(redacted.body)
    assert data["id"] == 42                      # untouched fields preserved
    assert data["customer"]["name"] == "Real Person"
    assert data["payment"]["amount"] == 9900
    assert "customer.email" in redacted.redactions
    assert "header:Authorization" in redacted.redactions


def test_redaction_extra_fields_and_types():
    f = Fixture(body=b'{"note": "call me", "count": 5, "flag": true}')
    redacted = redact_fixture(f, extra_fields=["note", "count", "flag"])
    data = json.loads(redacted.body)
    assert data == {"note": "[REDACTED]", "count": 0, "flag": False}


def test_redaction_non_json_body_unchanged():
    f = Fixture(body=b"plain text body", headers={"Cookie": "session=xyz"})
    redacted = redact_fixture(f)
    assert redacted.body == b"plain text body"
    assert redacted.headers["Cookie"] == "[REDACTED]"
