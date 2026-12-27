# Roadmap

## v0.1 (this release)
- Capture one webhook on localhost into a portable JSON fixture (raw bytes preserved)
- Redact known secret/PII headers and JSON fields, with a path-only report
- Providers: generic HMAC, GitHub, Shopify, Stripe (sign + verify, golden tests)
- Replay to localhost with re-signing, expected-status assertion, duplicate
  delivery (`--repeat`) for idempotency checks, text/JSON output, CI exit codes
- `export-pytest` to generate a regression test from a fixture

## Next
- More providers: Slack, Twilio, Linear, Discord (contributor-friendly modules)
- GitHub Action wrapping `replay` for CI
- Pre-commit hook that scans committed fixtures for unredacted secrets
- Response assertions: JSON-path equals/exists, max response time
- Fixture gallery of synthetic payloads per provider
- Publish to PyPI

## Later / ideas
- Capture multiple events into a sequence fixture (ordering tests)
- Record-and-assert handler response snapshots
- Vitest/Jest exporter

Non-goals: public tunnels, hosted capture/storage, dashboards, production
secret management. webhook-replay-kit stays offline-first and dependency-free.
