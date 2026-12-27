# Security policy

webhook-replay-kit handles webhook payloads and signing secrets, so security
reports are taken seriously.

## Reporting a vulnerability

Please do **not** open a public issue for a vulnerability. Use GitHub's
private vulnerability reporting on this repository (Security tab →
"Report a vulnerability"), or contact the maintainer
[@Shaariff53](https://github.com/Shaariff53) privately.

Include what you found, how to reproduce it with synthetic data, and the
impact you see. Never include real secrets or real customer payloads in a
report.

## Supported versions

Only the latest release is supported while the project is pre-1.0.

## Safety notes for users

- Use test secrets, never production secrets, in fixtures and CI.
- Redaction is best-effort. Review every fixture before committing it.
- Replay defaults to localhost; `--allow-remote` can trigger real side
  effects on the target — use it only against systems you own and intend
  to exercise.
