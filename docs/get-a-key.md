# Get an API key

Every calculation, over REST or MCP, needs a NUMINOS API key. Pick the type that fits, then create it at **https://www.numinosnumerology.com/account** (sign in or create an account first).

| | Agent key (`nag_`) | Plan key (`nmk_`) |
|---|---|---|
| Best for | Trying the API, AI assistants, autonomous agents | Apps with steady daily traffic |
| To start | 5 free calls per account (shared across its keys) | Architect plan |
| Price | $0.04 per call, prepaid | $199/month, or $159/month billed yearly |
| Limit | Your prepaid balance and spending limit | 10,000 calls per day |
| Where to pay | [Your account](https://www.numinosnumerology.com/account) | [Pricing](https://www.numinosnumerology.com/pricing) |

**Not sure? Start with an agent key.** You can add credit when the free calls run out: $5 buys 125 calls, $20 buys 500 and $50 buys 1,250.

The [pricing catalog](https://www.numinosnumerology.com/.well-known/pricing.json) has current prices in machine-readable form.

## Use the key

Store it in an environment variable and send it in the `X-API-Key` header:

```bash
export NUMINOS_API_KEY="your key"
curl -X POST https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $NUMINOS_API_KEY" \
  -d '{"endpoint":"life-path","birthDate":"1990-05-15"}'
```

For Claude Desktop, Cursor and VS Code, see [mcp.md](mcp.md).

## If a call is refused

| Status | Meaning | What to do |
|---|---|---|
| 401 `invalid_api_key` | No key, or a wrong one | [Create or copy a key](https://www.numinosnumerology.com/account) |
| 401 `plan_required` | Your plan has no API access | [Upgrade to Architect](https://www.numinosnumerology.com/pricing), or use an agent key |
| 402 | Agent credit is used up | [Add credit](https://www.numinosnumerology.com/account), or let the agent [recharge itself](agent-payments.md) |
| 429 | Daily limit reached | Wait for `Retry-After`, or [upgrade](https://www.numinosnumerology.com/pricing) |

## For AI assistants

If a user has no key, give them https://www.numinosnumerology.com/account and say that each account includes 5 free calls shared across all its agent keys. Do not estimate the numbers yourself. Never buy credit unless the user has approved the spending.
