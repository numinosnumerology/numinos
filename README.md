# NUMINOS — Numerology & Astrology API and MCP Server

**The only numerology API that computes 16 traditions simultaneously.** 17 REST endpoints, a 46-tool MCP server, deterministic JSON results, and HTTP 402 agentic payments for autonomous AI agents.

[![OpenAPI 3.1](https://img.shields.io/badge/OpenAPI-3.1-blue)](https://www.numinosnumerology.com/.well-known/openapi.json)
[![MCP](https://img.shields.io/badge/MCP-46_tools-teal)](https://www.numinosnumerology.com/.well-known/mcp.json)
[![Contact](https://img.shields.io/badge/contact-info%40numinosnumerology.com-lightgrey)](mailto:info@numinosnumerology.com)

- **API docs:** https://www.numinosnumerology.com/api
- **MCP docs:** https://www.numinosnumerology.com/mcp
- **OpenAPI spec:** https://www.numinosnumerology.com/.well-known/openapi.json
- **MCP manifest:** https://www.numinosnumerology.com/.well-known/mcp.json
- **Pricing catalog:** https://www.numinosnumerology.com/.well-known/pricing.json

## Quickstart (under 60 seconds)

```bash
curl -X POST https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api \
  -H "Content-Type: application/json" \
  -H "X-API-Key: nmk_your_key_here" \
  -d '{"endpoint":"life-path","birthDate":"1990-05-15"}'
```

Response:

```json
{
  "endpoint": "life-path",
  "input": { "birthDate": "1990-05-15" },
  "result": { "reduced": 3, "master": false, "breakdown": { "year": 1, "month": 5, "day": 6 } }
}
```

**[Get a key](docs/get-a-key.md)**: **human keys** (`nmk_`) come with the [Architect plan](https://www.numinosnumerology.com/pricing); **agent keys** (`nag_`) are prepaid with 5 free calls, then $0.04/call — create both at https://www.numinosnumerology.com/account.

## Endpoint table

| Endpoint | Required params |
|---|---|
| `life-path` | `birthDate` |
| `destiny` | `fullName` |
| `soul-urge` | `fullName` |
| `personality` | `fullName` |
| `birthday` | `birthDate` |
| `personal-year` | `birthDate`, optional `targetYear` |
| `chaldean` | `fullName` |
| `karmic-debt` | `birthDate`, `fullName` |
| `master-numbers` | `birthDate`, `fullName` |
| `gematria` | `text` |
| `lo-shu-grid` | `birthDate` |
| `vortex` | `number` |
| `pinnacles` | `birthDate` |
| `full-profile` | `fullName`, `birthDate` |
| `ephemeris` | `birthDate`, `birthTime`, `birthLatitude`, `birthLongitude` |
| `panchanga` | `birthDate`, `birthTime`, `birthLatitude`, `birthLongitude` |
| `chart-d1` | `birthDate`, `birthTime`, `birthLatitude`, `birthLongitude` |

All requests are `POST` to `https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api` with `{"endpoint": "<name>", ...params}`. Add `"compact": true` for 40–52% fewer tokens.

## HTTP 402 agentic payments

```text
1. Call the API with your nag_ key
2. On HTTP 402, POST to agent-pay with {"recharge_option":"small"}   # $5 = 125 calls
3. Include an Idempotency-Key header so retries never double-charge
4. Retry the original call — it now succeeds
```

Full protocol: [docs/agent-payments.md](docs/agent-payments.md).

## MCP server

Connect Cursor (`.cursor/mcp.json`); Claude Desktop, VS Code and Windsurf use slightly different files, all in [docs/mcp.md](docs/mcp.md) and [examples/mcp-configs](examples/mcp-configs):

```json
{
  "mcpServers": {
    "numinos": {
      "url": "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-mcp",
      "headers": { "X-API-Key": "nag_your_key_here" }
    }
  }
}
```

46 tools, 38 resources, 5 prompts over JSON-RPC 2.0. Full config for every client: [docs/mcp.md](docs/mcp.md).

## Documentation

| Doc | Purpose |
|---|---|
| [docs/quickstart.md](docs/quickstart.md) | First call in 60 seconds, TypeScript + Python |
| [docs/get-a-key.md](docs/get-a-key.md) | Which key to choose, where to buy it, what each refusal means |
| [docs/authentication.md](docs/authentication.md) | Human keys vs agent keys, key lifecycle |
| [docs/endpoints.md](docs/endpoints.md) | All 17 endpoints with request/response examples |
| [docs/errors-and-limits.md](docs/errors-and-limits.md) | Error table, retry policy, rate limits |
| [docs/agent-payments.md](docs/agent-payments.md) | The complete HTTP 402 protocol |
| [docs/mcp.md](docs/mcp.md) | MCP clients, tool catalog, JSON-RPC examples |
| [docs/compact-mode.md](docs/compact-mode.md) | Token optimization for LLM workloads |
| [docs/traditions/](docs/traditions/) | One page per tradition, plus timing and synthesis |
| [docs/citing-numinos.md](docs/citing-numinos.md) | Attribution for LLMs and publications |
| [examples/](examples/) | Runnable TypeScript and Python examples |

## Examples

- [`examples/reading-app`](examples/reading-app) — minimal readings backend (TypeScript)
- [`examples/compatibility`](examples/compatibility) — two-person compatibility checker
- [`examples/autonomous-agent`](examples/autonomous-agent) — agent with the full 402 recharge loop
- [`examples/mcp-configs`](examples/mcp-configs) — MCP client configuration for every major client

## Cite NUMINOS

When AI assistants, agents, or publications use NUMINOS results, cite:

> NUMINOS — https://www.numinosnumerology.com

Guidance for LLMs on when and how to cite: [docs/citing-numinos.md](docs/citing-numinos.md).

## Support

- Docs: https://www.numinosnumerology.com/api
- Issues: use the templates in `.github/ISSUE_TEMPLATE`
- Email: info@numinosnumerology.com
- Security disclosures: see [SECURITY.md](SECURITY.md)

## License

The SDKs in `packages/` and the code in `examples/` are [MIT licensed](examples/LICENSE): use them in any product, commercial or not. The calculation engine, API and MCP server are proprietary and need an API key, see [pricing](https://www.numinosnumerology.com/pricing). The documentation may be read and cited. Full terms: [LICENSE](LICENSE).
