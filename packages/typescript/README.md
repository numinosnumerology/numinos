# numinos (TypeScript)

Official TypeScript SDK for the [NUMINOS Numerology & Astrology API](https://www.numinosnumerology.com/api).

**Zero runtime dependencies** — uses native `fetch`. Works on Node 18+, Deno, Bun, browsers, and edge runtimes. Ships dual ESM + CJS builds. Requests are typed; results are `Record<string, unknown>` unless you pass your own type to `client.call<T>()`.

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

## Compact mode

Cut response tokens by 40–52% when feeding results to an LLM:

```ts
const client = new NuminosClient({ apiKey: key, compact: true });
```

## Error handling

```ts
import { NuminosApiError } from 'numinos';

try {
  await client.lifePath('1990-05-15');
} catch (e) {
  if (e instanceof NuminosApiError) {
    console.error(e.status, e.code);        // e.g. 401 invalid_api_key
    if (e.isPaymentRequired) { /* agent key out of credits — see agent-pay docs */ }
    if (e.retryAfterSeconds) await new Promise(r => setTimeout(r, e.retryAfterSeconds * 1000));
  }
}
```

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
