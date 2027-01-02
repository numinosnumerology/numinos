# Mock server

A local stand-in for the NUMINOS API and MCP server. No key, no network, no cost. One file, Python 3.9+, nothing to install. Run it from a clone of this repository:

```bash
python3 examples/mock-server/server.py                       # http://127.0.0.1:4010
python3 examples/mock-server/server.py --port 5000 --strict
```

| Live | Mock |
|---|---|
| `https://www.numinosnumerology.com/api/v1` | `http://127.0.0.1:4010/numinos-api` |
| `https://www.numinosnumerology.com/mcp` | `http://127.0.0.1:4010/numinos-mcp` |
| `https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay` | `http://127.0.0.1:4010/agent-pay` |

## It does not calculate

It replays answers recorded from the live API in [benchmarks/fixtures.json](../../benchmarks/fixtures.json). Each answer says what it is in the `X-Numinos-Mock` header:

| Header | Meaning |
|---|---|
| `recorded` | The live API gave this answer to this request |
| `example` | A real answer to **another** input. The shape is right, the numbers are not yours |
| `simulated` | An error, payment or protocol message made up by the mock |

With `--strict`, a request that was never recorded gets a 501 instead of an example. Never show mock numbers to users.

## Try the errors

| To see | Do this |
|---|---|
| 401 | Send no `X-API-Key` |
| 402, then a recharge | Use the key `nag_empty` and POST `{"recharge_option": "small"}` to `/agent-pay` |
| 400 | Leave out a required field |

Any other non-empty key is accepted.

## With the SDKs

```python
client = NuminosClient("any", base_url="http://127.0.0.1:4010/numinos-api")
```

```typescript
const client = new NuminosClient({ apiKey: "any", baseUrl: "http://127.0.0.1:4010/numinos-api" });
```
