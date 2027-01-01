# Agentic Payments — the HTTP 402 Protocol

NUMINOS supports HTTP 402 payments, so an AI agent can top up its own credit in the middle of a task, within the spending limit you set.

## How it works

1. **Call the API** with your agent key (`nag_`). Each account includes 5 free calls, shared across all its agent keys.
2. **Receive HTTP 402** when the balance is exhausted. The body contains everything the agent needs to self-serve.
3. **Recharge** by POSTing to the `pay_endpoint` from the 402 body.
4. **Retry the original call** — it now succeeds.

## The 402 response

```json
{
  "error": "payment_required",
  "message": "Agent has insufficient credits for this call.",
  "payment_url": "https://www.numinosnumerology.com/pricing",
  "price_cents": 4,
  "auto_pay_eligible": true,
  "pay_endpoint": "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay",
  "balance_endpoint": "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay/balance",
  "balance_cents": 0,
  "spending_limit_cents": 2000,
  "period_spent_cents": 500,
  "limit_exceeded": false,
  "remediation": "Recharge your agent key by POSTing to the pay_endpoint with recharge_option (small/medium/large), then retry this call."
}
```

Fields an agent should parse: `pay_endpoint` (where to recharge), `price_cents` (cost of the call that failed), `balance_endpoint` (where to check the balance), and `authentication_url` — present **only** when the card issuer demands 3D Secure, in which case a human must approve the payment in a browser.

## Recharge options

| Option | Cost | Calls added |
|---|---|---|
| `small` | $5 | 125 |
| `medium` | $20 | 500 |
| `large` | $50 | 1,250 |

Custom amounts: pass `amount_cents` instead of `recharge_option`.

## Recharge request

```bash
curl -X POST https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay \
  -H "Content-Type: application/json" \
  -H "X-API-Key: nag_your_key_here" \
  -H "Idempotency-Key: 7c9e6679-7425-40de-944b-e07fc1f90ae7" \
  -d '{"recharge_option": "small"}'
```

Response:

```json
{
  "success": true,
  "message": "Credits recharged successfully.",
  "amount_cents": 500,
  "calls_added": 125,
  "new_balance_cents": 500,
  "calls_available": 125,
  "receipt_url": "https://invoice.stripe.com/...",
  "payment_intent_id": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d"
}
```

**The `Idempotency-Key` header is essential.** If the request times out and you retry, the key guarantees the second POST returns the first payment's result instead of charging twice.

## Reference implementation (TypeScript)

The SDK never buys credit on its own: a 402 is reported to your code, and only your code calls `recharge`. This agent buys **at most one** recharge per task, so a fault on either side cannot drain the card.

```typescript
import { NuminosApiError, NuminosClient } from "numinos";

const client = new NuminosClient(process.env.NUMINOS_AGENT_KEY!);

async function buyOnce(): Promise<void> {
  try {
    await client.recharge("small"); // $5
  } catch (e) {
    // The answer was lost, so the payment may have gone through.
    // The same key makes the server return that payment instead of taking a second one.
    if (!(e instanceof NuminosApiError) || !e.outcomeUnknown || !e.idempotencyKey) throw e;
    await client.recharge("small", { idempotencyKey: e.idempotencyKey });
  }
}

async function withOneRecharge<T>(task: () => Promise<T>): Promise<T> {
  try {
    return await task();
  } catch (e) {
    if (!(e instanceof NuminosApiError) || !e.isPaymentRequired) throw e;
    if (e.body.auto_pay_eligible !== true || e.body.limit_exceeded === true || e.body.authentication_url) {
      throw e; // a person has to act: see e.helpUrl
    }
  }
  await buyOnce();
  return task(); // a second 402 is an error, not a reason to pay again
}

const profile = await withOneRecharge(() =>
  client.fullProfile({ fullName: "Ada Lovelace", birthDate: "1815-12-10" }));
```

Without the SDK, [`examples/autonomous-agent`](../examples/autonomous-agent) does the same with plain `fetch`. Python has the same methods: `client.recharge("small")` and `error.idempotency_key`.

## Balance check before long jobs

```bash
curl https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay/balance \
  -H "X-API-Key: nag_your_key_here"
```

Returns `balance_cents`, `calls_remaining`, `free_calls_remaining`, `spending_limit_cents`, `period_spent_cents`, and `auto_recharge` status.

## Ambiguous outcomes

If a recharge times out or the connection drops, **do not immediately retry blindly** — check the status endpoint first:

```bash
curl "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay/status?payment_intent_id=<uuid>" \
  -H "X-API-Key: nag_your_key_here"
```

`status` is one of `pending`, `succeeded`, `failed`, `refunded`. If `succeeded`, just retry the original API call.

## Auto-recharge (fully unattended operation)

A human owner can save a Stripe payment method via the SetupIntent flow at https://www.numinosnumerology.com/account and enable `auto_recharge`. When the balance drops below the threshold, the system charges the saved card automatically. If the issuer requires 3D Secure, the 402 response carries `authentication_url` for one-time human approval.

`enable auto_recharge` can also be set on the recharge request:

```json
{"recharge_option": "small", "auto_recharge": true}
```

## Spending limits

Agent keys carry `spending_limit_cents` (default $20.00 per period). When `period_spent_cents` reaches the limit, recharges return `limit_exceeded: true` and a human must raise the limit — a hard budget ceiling for runaway agents.
