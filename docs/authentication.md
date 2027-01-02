# Authentication

NUMINOS uses API keys passed in the `X-API-Key` header. No key yet? Start with [Get an API key](get-a-key.md). There are two key types with separate balances and lifecycles.

## Key types

| | Human API key | Agent key |
|---|---|---|
| Prefix | `nmk_` | `nag_` |
| Who/what uses it | Your server or app backend | Autonomous AI agents |
| Billing | Included with the Architect plan (10,000 calls/day) | Prepaid credit balance, $0.04/call |
| Free allowance | Plan-based | 5 free calls per account, shared across its agent keys |
| Payment protocol | Not applicable | HTTP 402 autonomous recharge |
| Create at | https://www.numinosnumerology.com/account | https://www.numinosnumerology.com/account |

## Passing the key

```http
X-API-Key: nmk_your_key_here
```

Every request to the REST API, the MCP server and `/agent-pay`, and their subpaths requires the header. Requests without a valid key return:

```json
{
  "error": "invalid_api_key",
  "message": "Invalid or missing API key.",
  "remediation": "Pass your key in the X-API-Key header. Get your key at https://www.numinosnumerology.com/account"
}
```

with HTTP status 401.

## Key security practices

- **Never ship a key in client-side code.** Browser-accessible JavaScript can be read by anyone. Calls belong on your backend.
- **Use environment variables** (`NUMINOS_API_KEY`) or a secrets manager — not hardcoded strings.
- **Rotate if exposed.** Create a new key, deploy it, then revoke the old one from the account page.
- **Prefer agent keys for agents.** They have spending limits (`spending_limit_cents`), optional auto-recharge caps, and a balance you can query, so a runaway agent cannot exceed a budget.

## Checking an agent balance

```bash
curl https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay/balance \
  -H "X-API-Key: nag_your_key_here"
```

Returns `balance_cents`, `calls_remaining`, `free_calls_remaining`, `spending_limit_cents`, and auto-recharge status. Agents should check this before long job runs.

## Related

- [agent-payments.md](agent-payments.md) — the HTTP 402 recharge protocol for agent keys
- [errors-and-limits.md](errors-and-limits.md) — 401 vs 402 vs 429 handling
