import { createServer, type IncomingMessage, type Server, type ServerResponse } from 'node:http';
import type { AddressInfo } from 'node:net';
import { inspect } from 'node:util';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { NuminosApiError, NuminosClient, NuminosValidationError, VERSION, type NuminosConfig } from '../src/index';
import pkg from '../package.json';

// A real HTTP server: mocked fetch cannot show stalled bodies, resets or redirects.
type Handler = (req: IncomingMessage & { body: string }, res: ServerResponse, n: number) => void;
const servers: Server[] = [];
const KEY = 'nag_test';

async function serve(handler: Handler) {
  const seen: { url: string; method: string; headers: IncomingMessage['headers']; body: string }[] = [];
  const server = createServer((req, res) => {
    let body = '';
    req.on('data', (d) => { body += d; });
    req.on('end', () => {
      seen.push({ url: req.url!, method: req.method!, headers: req.headers, body });
      handler(Object.assign(req, { body }), res, seen.length);
    });
  });
  servers.push(server);
  await new Promise<void>((r) => server.listen(0, '127.0.0.1', r));
  const baseUrl = `http://127.0.0.1:${(server.address() as AddressInfo).port}/numinos-api`;
  const client = (config: Partial<NuminosConfig<false>> = {}) => new NuminosClient({ apiKey: KEY, baseUrl, ...config });
  return { seen, client, baseUrl };
}
const json = (res: ServerResponse, status: number, body: unknown, headers = {}) => {
  res.writeHead(status, { 'Content-Type': 'application/json', ...headers });
  res.end(JSON.stringify(body));
};
const ok = (res: ServerResponse) => json(res, 200, { result: { reduced: 3 } });
const fail = (p: Promise<unknown>): Promise<NuminosApiError> => p.then(() => { throw new Error('did not fail'); }, (e) => e);

afterEach(() => {
  vi.unstubAllGlobals();
  for (const s of servers.splice(0)) { s.closeAllConnections(); s.close(); }
});

describe('timeouts and cancellation', () => {
  it('times out when the body stalls after the headers', async () => {
    const { client, seen } = await serve((_q, res) => { res.writeHead(200); res.write('{"res'); });
    const e = await fail(client({ timeoutMs: 80 }).lifePath('1990-05-15'));
    expect(e).toMatchObject({ status: 0, code: 'timeout', outcomeUnknown: true });
    expect(seen).toHaveLength(1);
  });

  it('times out when nothing answers, and the per-call timeout wins', async () => {
    const { client } = await serve(() => {});
    expect(await fail(client().lifePath('1990-05-15', { timeoutMs: 50 }))).toMatchObject({ code: 'timeout' });
  });

  it("rejects with the caller's reason when cancelled, also between retries", async () => {
    const { client, seen } = await serve((_q, res) => json(res, 429, {}, { 'Retry-After': '20' }));
    const controller = new AbortController();
    const reason = new Error('user left');
    const call = fail(client().lifePath('1990-05-15', { signal: controller.signal }));
    await vi.waitFor(() => expect(seen).toHaveLength(1));
    setTimeout(() => controller.abort(reason), 20);
    expect(await call).toBe(reason);
    expect(await fail(client().lifePath('1990-05-15', { signal: controller.signal }))).toBe(reason);
    expect(seen).toHaveLength(1);
  });
});

describe('retries never risk a second charge', () => {
  it('retries a short 429 and a 503 with the same Idempotency-Key', async () => {
    const { client, seen } = await serve((_q, res, n) => {
      if (n === 1) json(res, 429, {}, { 'Retry-After': '0' });
      else if (n === 2) json(res, 503, {}, { 'Retry-After': '0' });
      else ok(res);
    });
    expect((await client().lifePath('1990-05-15')).reduced).toBe(3);
    const keys = seen.map((s) => s.headers['idempotency-key']);
    expect(keys[0]).toMatch(/^[0-9a-f-]{36}$/);
    expect(new Set(keys).size).toBe(1);
  });

  it('reports the daily limit instead of waiting an hour', async () => {
    const { client, seen } = await serve((_q, res) => json(res, 429, { error: 'rate_limit_exceeded', retry_after_seconds: 3600 }));
    const e = await fail(client().lifePath('1990-05-15'));
    expect(e).toMatchObject({ status: 429, retryAfterSeconds: 3600, helpUrl: 'https://www.numinosnumerology.com/pricing' });
    expect(seen).toHaveLength(1);
  });

  it.each([500, 502, 504])('does not repeat a %i unless asked to', async (status) => {
    const { client, seen } = await serve((_q, res, n) => (n === 1 ? json(res, status, { error: 'internal_error' }) : ok(res)));
    expect(await fail(client().lifePath('1990-05-15'))).toMatchObject({ status, outcomeUnknown: true });
    expect(seen).toHaveLength(1);
    seen.length = 0;
    await client({ retryUnknownOutcome: true }).lifePath('1990-05-15');
    expect(seen).toHaveLength(2);
  });

  it('does not repeat a dropped connection, but does repeat a refused one', async () => {
    const { client, seen } = await serve((req) => { req.socket.destroy(); });
    expect(await fail(client().lifePath('1990-05-15'))).toMatchObject({ status: 0, code: 'network_error', outcomeUnknown: true });
    expect(seen).toHaveLength(1);

    const refused = vi.fn().mockRejectedValue(Object.assign(new TypeError('fetch failed'), { cause: { code: 'ECONNREFUSED' } }));
    vi.stubGlobal('fetch', refused);
    expect(await fail(client({ maxRetries: 1 }).lifePath('1990-05-15'))).toMatchObject({ outcomeUnknown: false });
    expect(refused).toHaveBeenCalledTimes(2);
  });

  it.each([400, 401, 402, 404])('never retries %i', async (status) => {
    const { client, seen } = await serve((_q, res) => json(res, status, { error: 'x' }, { 'X-Request-Id': 'req-1' }));
    expect(await fail(client().lifePath('1990-05-15'))).toMatchObject({ status, requestId: 'req-1', outcomeUnknown: false });
    expect(seen).toHaveLength(1);
  });
});

describe('unusable responses', () => {
  it.each([['<html>', 200], ['', 200], ['null', 200], ['[1]', 200], ['"x"', 200], ['{"error":"boom"}', 200], ['{"result":', 200]])(
    'turns %j into invalid_response', async (body, status) => {
      const { client } = await serve((_q, res) => { res.writeHead(status); res.end(body); });
      expect(await fail(client().lifePath('1990-05-15'))).toMatchObject({ code: 'invalid_response', outcomeUnknown: true });
    });

  it('keeps the text of a non-JSON error and survives odd bodies', async () => {
    const { client } = await serve((_q, res, n) => { res.writeHead(400); res.end(n === 1 ? 'Bad gateway page' : 'null'); });
    expect((await fail(client().lifePath('1990-05-15'))).message).toContain('Bad gateway page');
    expect(await fail(client().lifePath('1990-05-15'))).toMatchObject({ status: 400, code: 'http_error' });
  });

  it('reads Retry-After as an HTTP date', async () => {
    const at = new Date(Date.now() + 90_000).toUTCString();
    const { client } = await serve((_q, res) => json(res, 429, {}, { 'Retry-After': at }));
    const e = await fail(client().lifePath('1990-05-15'));
    expect(e.retryAfterSeconds).toBeGreaterThan(80);
    expect(e.retryAfterSeconds).toBeLessThanOrEqual(91);
  });
});

describe('the API key stays secret', () => {
  it('is never sent to a redirect target', async () => {
    const other = await serve((_q, res) => ok(res));
    const { client } = await serve((_q, res) => { res.writeHead(307, { Location: other.baseUrl }); res.end(); });
    expect(await fail(client().lifePath('1990-05-15'))).toMatchObject({ code: 'unexpected_redirect' });
    expect(other.seen).toHaveLength(0);
  });

  it('does not show up in logs, JSON or errors', async () => {
    const secret = 'nag_very-secret';
    const { client } = await serve((_q, res) => json(res, 401, { error: 'invalid_api_key', message: `Bad key ${secret}` }));
    const c = client({ apiKey: secret });
    const e = await fail(c.lifePath('1990-05-15'));
    for (const text of [inspect(c, { depth: 9, showHidden: true }), JSON.stringify(c), inspect(e, { depth: 9 }), JSON.stringify(e), String(e)]) {
      expect(text).not.toContain(secret);
    }
    expect(e.helpUrl).toBe('https://www.numinosnumerology.com/account');
  });

  it('accepts a trailing newline and refuses a broken key without repeating it', async () => {
    const { client, seen } = await serve((_q, res) => ok(res));
    await client({ apiKey: `${KEY}\n` }).lifePath('1990-05-15');
    expect(seen[0]!.headers['x-api-key']).toBe(KEY);
    for (const bad of ['nag_a b', 'nag_a\nX-Evil: 1', 'nag_ключ']) {
      let error: unknown;
      try { new NuminosClient(bad); } catch (e) { error = e; }
      expect(error).toBeInstanceOf(NuminosValidationError);
      expect(String(error)).not.toContain(bad);
    }
  });

  it('refuses addresses that would expose it', () => {
    for (const baseUrl of ['http://example.com', 'ftp://example.com', 'nope', 'https://u:p@example.com', 'https://example.com?a=1']) {
      expect(() => new NuminosClient({ apiKey: KEY, baseUrl })).toThrow(NuminosValidationError);
    }
  });
});

describe('agent payments', () => {
  it('reads the balance and payment status', async () => {
    const { client, seen } = await serve((req, res, n) => {
      if (n === 1) return json(res, 500, {});
      json(res, 200, req.url!.includes('status') ? { status: 'succeeded' } : { balance_cents: 496 });
    });
    expect((await client().balance()).balance_cents).toBe(496); // free, so the 500 is retried
    expect((await client().paymentStatus('a&b')).status).toBe('succeeded');
    expect(seen.map((s) => `${s.method} ${s.url}`)).toEqual([
      'GET /agent-pay/balance', 'GET /agent-pay/balance', 'GET /agent-pay/status?payment_intent_id=a%26b',
    ]);
  });

  it('never retries a recharge itself, and hands back the key that makes a repeat safe', async () => {
    const { client, seen } = await serve((req, res, n) => (n === 1 ? req.socket.destroy() : json(res, 200, { success: true, calls_added: 125 })));
    const c = client({ maxRetries: 5, retryUnknownOutcome: true });
    const e = await fail(c.recharge('small'));
    expect(e).toMatchObject({ outcomeUnknown: true });
    expect(seen).toHaveLength(1);
    await c.recharge('small', { idempotencyKey: e.idempotencyKey! });
    expect(seen[1]!.headers['idempotency-key']).toBe(seen[0]!.headers['idempotency-key']);
    expect(JSON.parse(seen[1]!.body)).toEqual({ recharge_option: 'small' });
  });

  it('never recharges on a 402', async () => {
    const { client, seen } = await serve((_q, res) => json(res, 402, { error: 'payment_required', payment_url: 'https://www.numinosnumerology.com/pricing' }));
    const e = await fail(client().lifePath('1990-05-15'));
    expect(e).toMatchObject({ isPaymentRequired: true, helpUrl: 'https://www.numinosnumerology.com/pricing' });
    expect(seen.map((s) => s.url)).toEqual(['/numinos-api']);
  });

  it('fails when the API says the recharge did not happen', async () => {
    const { client } = await serve((_q, res) => json(res, 200, { success: false, limit_exceeded: true }));
    const e = await fail(client().recharge({ amountCents: 700 }));
    expect(e).toMatchObject({ code: 'recharge_failed', body: { limit_exceeded: true } });
  });

  it('refuses plan keys and amounts that make no sense', async () => {
    const { client, seen } = await serve((_q, res) => ok(res));
    await expect(client({ apiKey: 'nmk_test' }).balance()).rejects.toThrow(/nag_/);
    for (const bad of ['huge', 'toString', { amountCents: 0 }, { amountCents: 1.5 }, { amountCents: NaN }, null, 5]) {
      await expect(client().recharge(bad as never)).rejects.toBeInstanceOf(NuminosValidationError);
    }
    expect(seen).toHaveLength(0);
  });
});

describe('requests', () => {
  it('cannot have their endpoint replaced, and refuse misspelled options', async () => {
    const { client, seen } = await serve((_q, res) => ok(res));
    await client().call('life-path', { endpoint: 'full-profile', birthDate: '1990-05-15' });
    expect(JSON.parse(seen[0]!.body).endpoint).toBe('life-path');
    const input = { birthDate: '1990-05-15', birthTime: '14:30', birthLatitude: 1, birthLongitude: 1, ayanamsa: 'raman' };
    await expect(client().ephemeris(input as never)).rejects.toMatchObject({ field: 'ayanamsa' });
    expect(seen).toHaveLength(1);
  });

  it('leave Idempotency-Key out in browsers, where CORS would block the call', async () => {
    const { client, seen } = await serve((_q, res) => ok(res));
    vi.stubGlobal('document', {});
    await client().lifePath('1990-05-15');
    expect(seen[0]!.headers['idempotency-key']).toBeUndefined();
  });

  it('identify the SDK version and nothing else about you', async () => {
    const { client, seen } = await serve((_q, res) => ok(res));
    await client().lifePath('1990-05-15');
    expect(VERSION).toBe(pkg.version);
    expect(seen[0]!.headers['x-client-info']).toBe(`numinos-js/${pkg.version}`);
    expect(Object.keys(seen[0]!.headers).filter((h) => h.startsWith('x-')).sort()).toEqual(['x-api-key', 'x-client-info']);
  });

  it('refuse impossible settings', () => {
    for (const bad of [{ timeoutMs: 0 }, { timeoutMs: NaN }, { timeoutMs: Infinity }, { maxRetries: -1 }, { maxRetries: 1.5 }]) {
      expect(() => new NuminosClient({ apiKey: KEY, ...bad })).toThrow(NuminosValidationError);
    }
  });
});
