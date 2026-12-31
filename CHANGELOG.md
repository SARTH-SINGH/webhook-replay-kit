# Changelog

## Unreleased
- `replay` now supports repeatable `--assert-json PATH=VALUE` response
  assertions (dot-separated keys, array indexes, typed JSON values), with
  path-focused failure output that never prints actual response values.
  Contributed by @marcelobregoli in #6, closing #3. Test suite: 33 tests.

## 0.1.0 — 2026-12-27
First release: capture, redact, sign/verify (generic, GitHub, Shopify,
Stripe), replay with duplicate-delivery idempotency checks, inspect, and
pytest export. Standard library only; 27 tests.
