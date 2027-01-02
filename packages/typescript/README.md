# numinos (TypeScript)

Official TypeScript SDK for the [NUMINOS Numerology & Astrology API](https://www.numinosnumerology.com/api).

**Zero runtime dependencies** — uses native `fetch`. Works on Node 18+, Deno, Bun, browsers, and edge runtimes. Ships dual ESM + CJS builds. Requests and results are typed.

## Install

> **Not on npm yet.** Until the first release, build it from source: clone the repo, run `npm ci && npm run build` in `packages/typescript`, then `npm install /path/to/numinos/packages/typescript` in your app.

```bash
npm install numinos
```

## Quickstart

You need an API key: [create one here](https://www.numinosnumerology.com/account). Each account includes 5 free calls, shared across all its agent keys.

```ts
import { NuminosClient } from 'numinos';

const client = new NuminosClient(process.env.NUMINOS_API_KEY!);

const lifePath = await client.lifePath('1990-05-15');
console.log(lifePath.reduced); // 3
```

Every one of the 17 REST endpoints has a typed method: `lifePath`, `destiny`, `soulUrge`, `personality`, `birthday`, `personalYear`, `karmicDebt`, `masterNumbers`, `pinnacles`, `chaldean`, `gematria`, `loShuGrid`, `vortex`, `fullProfile`, `ephemeris`, `panchanga`, `chartD1`. For anything newer, use `client.call(endpoint, params)`.

Astrology methods need the birth place's time zone:

```typescript
const chart = await client.chartD1({
  birthDate: "1990-05-15",
  birthTime: "14:30",
  birthLatitude: 40.7128,
  birthLongitude: -74.006,
  birthTimezone: "America/New_York",
});
```

A few results are currently wrong, such as the panchanga weekday in Asia and Australia. Read [known wrong results](https://github.com/numinosnumerology/numinos/blob/main/docs/verification.md) first.


## Results are typed

Every documented field has a type, so your editor completes `lifePath.breakdown.year` and `tsc` catches a wrong name. Ephemeris, panchanga and chart results stay `Record<string, unknown>` until the API publishes their field names.

## Compact mode

Shorter field names, for feeding results to an LLM ([how much it saves](https://github.com/numinosnumerology/numinos/blob/main/docs/compact-mode.md)). Results are then untyped, because `reduced` becomes `r`:

```ts
const client = new NuminosClient({ apiKey: key, compact: true });
```

## Bad input costs nothing

Impossible dates (`1990-02-31`), wrong formats and misspelled options are refused with a `NuminosValidationError` before a call is spent. Names are sent exactly as you give them: the SDK never changes accents or spelling.

## Errors and retries

```ts
import { NuminosApiError } from 'numinos';

try {
  await client.lifePath('1990-05-15');
} catch (e) {
  if (e instanceof NuminosApiError) {
    console.error(e.status, e.code, e.requestId); // e.g. 401 invalid_api_key
    if (e.helpUrl) console.error(`Fix it here: ${e.helpUrl}`); // create a key, buy a plan or add credit
  }
}
```

The client retries only what cannot have been charged: failed connections, 429 and 503, up to twice and never waiting more than 30 seconds. After a timeout, dropped connection or 500, `e.outcomeUnknown` is true: the call may have been billed, so the SDK leaves the decision to you (`retryUnknownOutcome: true` turns retries on).

| Option | Default | |
|---|---|---|
| `timeoutMs` | 30000 | Per attempt, including reading the response |
| `maxRetries` | 2 | 0 turns retries off |
| `retryUnknownOutcome` | `false` | Also retry calls that may already be billed |

Each method also takes `{ signal, timeoutMs, idempotencyKey }` as its last argument.

## Agent credit

With an agent key (`nag_`) you can read the balance and buy credit. The SDK never buys on its own:

```ts
const { calls_remaining } = await client.balance(); // free
await client.recharge('small');                     // charges $5 to the saved card
```

If a recharge fails with `e.outcomeUnknown`, repeat it with `{ idempotencyKey: e.idempotencyKey }` so you cannot pay twice. Details: [agent payments](https://github.com/numinosnumerology/numinos/blob/main/docs/agent-payments.md).

## Authentication

| Key prefix | Source | Use |
|---|---|---|
| `nmk_` | [Architect plan](https://www.numinosnumerology.com/pricing) | Server-side apps |
| `nag_` | [Your account](https://www.numinosnumerology.com/account), 5 free calls per account | Autonomous agents, prepaid per-call billing |

Keys are secrets: server-side only, never in client-side bundles or repos.

## Links

- [API docs](https://www.numinosnumerology.com/api) · [MCP server](https://www.numinosnumerology.com/mcp) · [Pricing](https://www.numinosnumerology.com/pricing)
- Repo root README for the full endpoint table, MCP tool catalog (46 tools), and the HTTP 402 agent-pay flow.

## License

MIT. The NUMINOS API itself is a paid service and needs a key, see [pricing](https://www.numinosnumerology.com/pricing).
