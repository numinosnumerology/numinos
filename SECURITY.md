# Security Policy

## Reporting a vulnerability

Report security vulnerabilities privately to **info@numinosnumerology.com** with the subject line `SECURITY:`. Include a description, reproduction steps, and impact assessment.

Do not open public issues for security problems.

## Scope

- **In scope:** the public API (`/numinos-api`), MCP server (`/numinos-mcp`), payment endpoints (`/agent-pay`, `/agent-pay/balance`, `/agent-pay/status`), and the discovery files served from numinosnumerology.com.
- **Out of scope:** the Supabase project infrastructure itself, the consumer web app outside the API surface, and social engineering.

## Safe harbor

We will not pursue action against researchers who report in good faith, avoid privacy violations, avoid service degradation, and give us reasonable time to fix before public disclosure.

## API key handling guidance for integrators

- Keys are secrets. Treat `nmk_` and `nag_` keys with the same care as passwords.
- Server-side only; never embed in client bundles, mobile binaries, or public repos.
- Rotate immediately on suspected exposure via the account page.
- Agent keys carry spending limits by design — set `spending_limit_cents` to your real budget.
