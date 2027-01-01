# Autonomous Agent Example

An agent that calls NUMINOS, handles HTTP 402 autonomously, and verifies its results — the complete production loop in TypeScript, with zero dependencies.

## Run it

```bash
# 1. Dry-run first: no key, no network, no spending. Simulates the full
#    balance-check -> call -> 402 -> recharge -> retry loop in memory.
npm install
npm run dry-run

# 2. Live mode: requires an agent key (nag_...) and spends real credits.
NUMINOS_AGENT_KEY=nag_your_key npm start
```

## What the loop does

1. **Balance check** before the run (fail fast on an empty account).
2. **Call** `full-profile` with `compact: true` (shorter field names for an LLM).
3. On **HTTP 402**: recharge via `agent-pay` with one UUID `Idempotency-Key` per purchase. If the response is lost, the recharge is retried with that same key.
4. On **HTTP 429**: wait for `Retry-After` and retry, at most twice. A wait over a minute, such as the daily limit, is reported instead.
5. **One recharge per run**, so a fault can never drain the card.
6. **Human-in-the-loop detection**: surfaces `authentication_url` (3D Secure) and `limit_exceeded` instead of failing silently.

## Why the Idempotency-Key matters

If a recharge response is lost mid-flight (network blip, timeout), a naive retry would double-charge. Sending the same `Idempotency-Key` UUID makes the retry safe: the server recognizes it and returns the original result. The dry run drops the first recharge response on purpose, so you can watch the retry being replayed instead of charged twice.

## Files

- `agent.ts` — the entire loop, single file, heavily commented.
- `../mcp-configs/` — if you want the agent to use the MCP server instead of raw REST.
