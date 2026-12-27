# Contributing to webhook-replay-kit

Thanks for helping make webhook testing less painful. Small, well-tested
contributions are very welcome — especially new provider modules.

## Setup

```bash
git clone https://github.com/Shaariff53/webhook-replay-kit
cd webhook-replay-kit
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m pytest
```

Python 3.11+. Runtime dependencies: none (standard library only) — please
keep it that way unless there's a strong reason.

## Good first contributions

- **A new provider** (Slack, Twilio, Linear, Discord, …): add a class in
  `src/webhook_replay_kit/providers.py` implementing `sign`/`verify` and
  `signature_header`, register it in `PROVIDERS`, and add golden test
  vectors in `tests/test_providers.py` — a known secret + body + expected
  signature from the provider's official docs, plus tampered-body and
  wrong-secret cases.
- **Redaction rules**: new sensitive field/header names, with a test proving
  the original value does not appear in the output.
- **Exporters / examples**: a Vitest or framework example, or a synthetic
  example fixture (fake data only — never real payloads, secrets, or PII).
- **Docs**: a clearer explanation or a handler example for your framework.

Check the [good first issues](https://github.com/Shaariff53/webhook-replay-kit/labels/good%20first%20issue)
and comment on one before starting, so work isn't duplicated.

## Rules that keep users safe

- Never print, log, or store a secret. Secrets come only from an env var
  the user names.
- Replay stays localhost-only by default; remote targets need the explicit
  `--allow-remote` flag.
- Redaction reports list paths changed, never original values.
- Test fixtures use synthetic data only.

## Pull requests

1. Fork, branch (`feat/slack-provider`, `fix/redact-phone`, …).
2. Add or update tests; `python -m pytest` must pass.
3. Keep the change focused; describe the problem, the change, and how you
   tested it. Link the issue it addresses.
4. Be kind in review — see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

Maintainer: [@Shaariff53](https://github.com/Shaariff53). Reviews are
best-effort; a friendly ping after a week is fine.
