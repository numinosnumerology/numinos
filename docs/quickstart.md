# Quickstart

Make your first NUMINOS call in under 60 seconds.

## 1. Get a key

Create one at https://www.numinosnumerology.com/account. [Get an API key](get-a-key.md) compares the two types and their prices.

- **Human API key** (`nmk_`): included with the Architect plan. Create at https://www.numinosnumerology.com/account
- **Agent key** (`nag_`): prepaid balance for AI agents. 5 free calls per account (shared across its keys), then $0.04/call. Create at the same page.

## 2. Your first call

### curl

```bash
curl -X POST https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api \
  -H "Content-Type: application/json" \
  -H "X-API-Key: nmk_your_key_here" \
  -d '{"endpoint":"life-path","birthDate":"1990-05-15"}'
```

### TypeScript

```typescript
const res = await fetch("https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api", {
  method: "POST",
  headers: { "Content-Type": "application/json", "X-API-Key": process.env.NUMINOS_API_KEY! },
  body: JSON.stringify({ endpoint: "life-path", birthDate: "1990-05-15" }),
});
if (!res.ok) throw new Error(`NUMINOS error ${res.status}: ${await res.text()}`);
const data = await res.json();
console.log(data.result.reduced); // 3
```

### Python

```python
import os, requests

resp = requests.post(
    "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api",
    headers={"X-API-Key": os.environ["NUMINOS_API_KEY"]},
    json={"endpoint": "life-path", "birthDate": "1990-05-15"},
)
resp.raise_for_status()
print(resp.json()["result"]["reduced"])  # 3
```

## 3. Compute a full profile

One call, all 16 traditions:

```bash
curl -X POST https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api \
  -H "Content-Type: application/json" \
  -H "X-API-Key: nmk_your_key_here" \
  -d '{"endpoint":"full-profile","fullName":"Ada Lovelace","birthDate":"1815-12-10"}'
```

The `full-profile` endpoint returns 200+ deterministic calculations: Life Path, Destiny, Soul Urge, Personality, Birthday, Personal Year, Pinnacles, Karmic Debt, Master Numbers, Lo Shu Grid, Chaldean, Mayan Tzolkin/Haab/Long Count, Tibetan Mewa, Zoroastrian Roj/Mah, Vortex circuit, Nakshatra, and more.

## 4. Compact mode (for LLMs)

Add `"compact": true` to any request for shorter field names, useful when an LLM reads the result:

```json
{"endpoint": "full-profile", "fullName": "Ada Lovelace", "birthDate": "1815-12-10", "compact": true}
```

## Next steps

- All 17 endpoints with real responses: [endpoints.md](endpoints.md)
- Errors, retries, and rate limits: [errors-and-limits.md](errors-and-limits.md)
- Building an autonomous agent: [agent-payments.md](agent-payments.md)
- Connecting Claude Desktop or Cursor: [mcp.md](mcp.md)
