# Reading App Example

A minimal personal-readings backend in TypeScript: one POST to `full-profile` returns structured results from all 16 traditions (200+ deterministic values — JSON, not generated text).

## Run it

```bash
# 1. Dry-run: no key, no network. Uses responses shaped exactly like production.
npm install
npm run dry-run

# 2. Live: requires NUMINOS_API_KEY (nmk_...) and spends one API call.
NUMINOS_API_KEY=nmk_your_key npm start
```

## What it shows

- The single-endpoint pattern: `{"endpoint": "full-profile", "fullName": ..., "birthDate": ...}` with the `X-API-Key` header.
- Error handling: non-2xx responses carry `{error, message, remediation}`.
- Where the key lives: a server-side environment variable, never client-side code.
- The shape of the response: `result.lifePath.reduced`, `result.destiny.reduced`, `result.soulUrge.reduced`, `result.personality.reduced`.

## Production notes

- In a web app, wrap this in a server route (Next.js route handler, Express, Hono) so the key stays server-side.
- Pass `compact: true` when the result feeds an LLM.
- For framework-ready code, see the [quickstart](../../docs/quickstart.md) and the [`numinos` TypeScript SDK](../../packages/typescript/).
