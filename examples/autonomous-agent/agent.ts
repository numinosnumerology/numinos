/**
 * Autonomous Agent Example — the complete HTTP 402 production loop.
 *
 * Modes:
 *   npm start                 LIVE mode. Requires NUMINOS_AGENT_KEY (nag_...). Spends real credits.
 *   npm run dry-run           MOCK mode. No network, no key, no spending. Simulates the
 *                             full balance-check -> call -> 402 -> recharge -> retry loop
 *                             against a scripted in-memory server, including the
 *                             Idempotency-Key retry-safety path.
 *
 * The mock transport implements the same request/response contract as the production
 * NUMINOS API (documented in docs/agent-payments.md and spec/openapi.json), so dry-run
 * exercises exactly the code paths that run live.
 */

const API = "https://www.numinosnumerology.com/api/v1";
const PAY = "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay";

const DRY_RUN = process.argv.includes("--dry-run");
const apiKey = DRY_RUN ? "nag_dry_run_unused" : process.env.NUMINOS_AGENT_KEY ?? "";

interface NuminosResult {
  endpoint: string;
  result: Record<string, unknown>;
}

interface AgentPayBody {
  calls_added?: number;
  new_balance_cents?: number;
  auto_pay_eligible?: boolean;
  limit_exceeded?: boolean;
  authentication_url?: string;
}

interface FetchLike {
  (url: string, init?: RequestInit): Promise<Response>;
}

// ── Mock transport (dry-run only) ────────────────────────────────────────────

function createMockFetch(): { fetch: FetchLike; seenIdempotencyKeys: Set<string> } {
  let callsAvailable = 0; // empty balance forces the 402 path on first call
  const seenIdempotencyKeys = new Set<string>();

  const json = (status: number, body: unknown, headers: Record<string, string> = {}) =>
    new Response(JSON.stringify(body), {
      status,
      headers: { "Content-Type": "application/json", ...headers },
    });

  return {
    seenIdempotencyKeys,
    async fetch(url: string, init?: RequestInit): Promise<Response> {
      const body = init?.body ? JSON.parse(String(init.body)) : {};
      const idem = new Headers(init?.headers).get("Idempotency-Key");

      if (url.endsWith("/agent-pay/balance")) {
        return json(200, { total_calls_available: callsAvailable });
      }
      if (url.endsWith("/agent-pay")) {
        if (!idem) return json(400, { error: "missing_idempotency_key" });
        if (seenIdempotencyKeys.has(idem)) {
          // Replay: same key must NOT double-charge.
          return json(200, { calls_added: 125, new_balance_cents: 500, replayed: true });
        }
        seenIdempotencyKeys.add(idem);
        callsAvailable += 125;
        // Charged, but the response is lost: the client must retry with the same key.
        throw new TypeError("simulated network failure after the charge");
      }
      if (url === API) {
        if (callsAvailable <= 0) {
          return json(402, {
            error: "insufficient_credits",
            auto_pay_eligible: true,
            recharge_options: { small: { usd: 5, calls: 125 } },
          });
        }
        callsAvailable -= 1;
        return json(200, {
          endpoint: body.endpoint,
          result: { simulated: true, endpoint: body.endpoint },
        });
      }
      return json(404, { error: "not_found", message: url });
    },
  };
}

// ── Production agent loop (identical in both modes) ─────────────────────────

async function checkBalance(doFetch: FetchLike): Promise<number> {
  const res = await doFetch(`${PAY}/balance`, {
    headers: { "X-API-Key": apiKey },
  });
  if (!res.ok) throw new Error(`Balance check failed: ${res.status}`);
  const data = (await res.json()) as { total_calls_available?: number };
  return data.total_calls_available ?? 0;
}

async function recharge(doFetch: FetchLike): Promise<void> {
  // One key per purchase, reused on every retry, so a lost response cannot charge twice.
  const idempotencyKey = crypto.randomUUID();
  const attempt = () => doFetch(PAY, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": apiKey,
      "Idempotency-Key": idempotencyKey,
    },
    body: JSON.stringify({ recharge_option: "small" }),
    signal: AbortSignal.timeout(30_000),
  });
  const res = await attempt().catch((e: unknown) => {
    console.error(`[agent] recharge response lost (${e instanceof Error ? e.message : e}); retrying with the same Idempotency-Key`);
    return attempt();
  });
  if (res.status === 402) {
    const body = (await res.json()) as AgentPayBody;
    if (body.limit_exceeded) throw new Error("Spending limit reached; human must raise it.");
    if (body.authentication_url) throw new Error(`3D Secure approval needed: ${body.authentication_url}`);
    throw new Error("Recharge requires human action.");
  }
  if (!res.ok) throw new Error(`Recharge failed: ${res.status}`);
  const data = (await res.json()) as AgentPayBody;
  console.error(`[agent] recharged: +${data.calls_added} calls (balance ${data.new_balance_cents}c)`);
}

let recharges = 0;
let rateLimitWaits = 0;

async function callWithAutoPay(doFetch: FetchLike, body: Record<string, unknown>): Promise<NuminosResult> {
  const res = await doFetch(API, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-API-Key": apiKey },
    body: JSON.stringify(body),
  });

  if (res.status === 402) {
    // One purchase per run. A second 402 right after paying is a fault, not a reason to pay again.
    if (recharges >= 1) throw new Error("Still no credit after a recharge: stopping before spending more.");
    recharges++;

    const e402 = (await res.json()) as AgentPayBody;
    if (!e402.auto_pay_eligible) throw new Error("Auto-pay not eligible for this key.");
    if (e402.authentication_url) throw new Error(`3D Secure needed: ${e402.authentication_url}`);

    await recharge(doFetch);
    return callWithAutoPay(doFetch, body);
  }

  if (!res.ok) {
    if (res.status === 429) {
      const retryAfter = Number(res.headers.get("Retry-After") ?? "60");
      if (!(retryAfter <= 60) || rateLimitWaits >= 2) throw new Error(`Rate limited: try again in ${retryAfter} s.`);
      rateLimitWaits++;
      console.error(`[agent] rate limited; sleeping ${retryAfter}s`);
      await new Promise((r) => setTimeout(r, retryAfter * 1000));
      return callWithAutoPay(doFetch, body);
    }
    throw new Error(`NUMINOS ${res.status}: ${await res.text()}`);
  }
  return (await res.json()) as NuminosResult;
}

// ── Run ──

async function main() {
  const doFetch: FetchLike = DRY_RUN ? createMockFetch().fetch : globalThis.fetch;

  console.error(`[agent] mode: ${DRY_RUN ? "DRY-RUN (mocked transport)" : "LIVE"}`);
  console.error(`[agent] starting; balance: ${await checkBalance(doFetch)} calls`);

  const profile = await callWithAutoPay(doFetch, {
    endpoint: "full-profile",
    fullName: "Ada Lovelace",
    birthDate: "1815-12-10",
    compact: true,
  });

  console.log(JSON.stringify(profile, null, 2));
  console.error(`[agent] done; balance: ${await checkBalance(doFetch)} calls`);
}

main().catch((e) => {
  console.error(`[agent] fatal: ${e instanceof Error ? e.message : e}`);
  process.exit(1);
});
