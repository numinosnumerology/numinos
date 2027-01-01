# Errors, Retries, and Rate Limits

## Error responses

Every error is JSON with a consistent shape: `error` (machine code), `message` (human-readable), and `remediation` (what to do next). Some also include `documentation` or `request_id`.

| Status | `error` | Meaning | What to do |
|---|---|---|---|
| 400 | (validation message) | Missing or invalid parameter | Read the message — it names the exact constraint (e.g. "birthDate must be in YYYY-MM-DD format") |
| 401 | `invalid_api_key` | Key missing or invalid | Set the `X-API-Key` header; create a key at https://www.numinosnumerology.com/account |
| 401 | `plan_required` | API access needs the Architect plan | Upgrade at https://www.numinosnumerology.com/pricing |
| 402 | `payment_required` | Agent credit balance exhausted | Follow the [HTTP 402 protocol](agent-payments.md) |
| 404 | (varies) | Unknown payment intent / resource | Check identifiers |
| 429 | `rate_limit_exceeded` | Plan's daily call limit hit | Back off; honor the `Retry-After` header (seconds) |
| 500 | `internal_error` | Server error | See the retry policy below; include `request_id` in support messages |

## Retry policy

- **400**: do not retry — fix the request.
- **401**: do not retry — fix authentication.
- **402**: safe to retry after recharging. Use an `Idempotency-Key` on recharge calls so a retry never double-charges.
- **429**: retry after the `Retry-After` interval (the server returns 3600 seconds when the daily window is exhausted).
- **503**: retry with exponential backoff (1s, 2s, 4s...) and jitter.
- **500, 502, 504, timeouts and dropped connections**: the server may already have processed and billed the call. Retry only if paying twice is acceptable, and send the same `Idempotency-Key` each time.

The API accepts an `Idempotency-Key` header on the calculation endpoint too. Use one unique key per logical request.

### What the SDKs do for you

| Situation | TypeScript and Python SDK |
|---|---|
| Connection never made, 429, 503 | Up to 2 retries, if the wait is 30 seconds or less |
| Daily limit (`Retry-After: 3600`) | Reported at once, never slept through |
| 500, 502, 504, timeout, dropped connection | Reported with `outcomeUnknown` / `outcome_unknown`; retried only if you turn on `retryUnknownOutcome` / `retry_unknown_outcome` |
| 400, 401, 402, 404 | Never retried |
| Recharge | Never retried and never started by the SDK |
| Impossible input, such as 31 February | Refused before sending, so it costs nothing |

## Rate limits

Limits are per plan tier, per rolling 24-hour window:

| Plan | Calls/day |
|---|---|
| Seeker (free) | 10 |
| Initiate | 100 |
| Adept | 500 |
| Oracle | 2,000 |
| Master | 5,000 |
| Architect | 10,000 |

Only the Architect plan includes an API key (`nmk_`). On the other plans these limits apply to your use of NUMINOS without one. The 5 free API calls are separate: they come once per account, with an agent key.

Agent keys (`nag_`) do not use the plan windows — they draw down a prepaid balance instead, with a configurable spending limit.

A 429 response looks like:

```json
{
  "error": "rate_limit_exceeded",
  "message": "500/500 calls in the last 24 hours on the adept plan.",
  "retry_after_seconds": 3600,
  "remediation": "Wait for the rate limit window to reset, or upgrade your plan at https://www.numinosnumerology.com/pricing"
}
```

with a `Retry-After: 3600` header.

## Timeout handling for agent-pay

A recharge POST that times out may have succeeded. Reconcile with the status endpoint rather than blindly retrying:

```bash
curl "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay/status?payment_intent_id=<uuid>" \
  -H "X-API-Key: nag_your_key_here"
```

Returns `status` (`pending` | `succeeded` | `failed` | `refunded`), `amount_cents`, and `receipt_url`. Combined with the `Idempotency-Key` header, this makes payment state machine-safe.
