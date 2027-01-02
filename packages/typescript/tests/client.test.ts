import { describe, it, expect, vi, afterEach } from 'vitest';
import { NuminosClient, NuminosApiError, RECHARGE_OPTIONS } from '../src/index';

const BASE = 'https://example.test/api';

function mockFetch(status: number, body: unknown, headers: Record<string, string> = {}) {
  const fn = vi.fn().mockResolvedValue(new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json', ...headers },
  }));
  vi.stubGlobal('fetch', fn);
  return fn;
}

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe('NuminosClient', () => {
  it('sends endpoint, params, and X-API-Key to the configured base URL', async () => {
    const fetchMock = mockFetch(200, { result: { lifePathNumber: 7 } });
    const client = new NuminosClient({ apiKey: 'nmk_test', baseUrl: BASE });
    const out = await client.lifePath('1990-05-15');
    expect(out).toEqual({ lifePathNumber: 7 });
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe(BASE);
    expect(init.method).toBe('POST');
    expect(init.headers['X-API-Key']).toBe('nmk_test');
    expect(JSON.parse(init.body)).toEqual({ endpoint: 'life-path', birthDate: '1990-05-15' });
  });

  it('calls the public address by default, and the payment address for balance', async () => {
    const client = new NuminosClient('nag_test');
    let fetchMock = mockFetch(200, { result: {} });
    await client.lifePath('1990-05-15');
    expect(fetchMock.mock.calls[0][0]).toBe('https://www.numinosnumerology.com/api/v1');
    fetchMock = mockFetch(200, { total_calls_available: 5 });
    await client.balance();
    expect(fetchMock.mock.calls[0][0]).toBe(
      'https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay/balance');
  });

  it('adds compact:true when configured', async () => {
    const fetchMock = mockFetch(200, { result: {} });
    const client = new NuminosClient({ apiKey: 'nmk_test', baseUrl: BASE, compact: true });
    await client.destiny('Ada Lovelace');
    expect(JSON.parse(fetchMock.mock.calls[0][1].body).compact).toBe(true);
  });

  it('returns typed error body and Retry-After on failure', async () => {
    mockFetch(401, { error: 'invalid_api_key', message: 'Bad key' });
    const client = new NuminosClient('nmk_bad');
    await expect(client.lifePath('1990-05-15')).rejects.toMatchObject({
      status: 401,
      code: 'invalid_api_key',
    });
  });

  it('exposes isPaymentRequired on 402 and parses Retry-After on 429', async () => {
    mockFetch(402, { error: 'insufficient_credits', message: 'Recharge required' });
    const client = new NuminosClient('nag_test');
    const err = await client.lifePath('1990-05-15').catch((e) => e);
    expect(err).toBeInstanceOf(NuminosApiError);
    expect(err.isPaymentRequired).toBe(true);

    mockFetch(429, { error: 'rate_limited', message: 'Slow down' }, { 'Retry-After': '3600' });
    const err2 = await client.lifePath('1990-05-15').catch((e) => e);
    expect(err2.retryAfterSeconds).toBe(3600);
  });

  it('rejects an empty key at construction', () => {
    expect(() => new NuminosClient('')).toThrow(/API key/i);
  });
});

describe('RECHARGE_OPTIONS', () => {
  it('matches published agent-pay pricing', () => {
    expect(RECHARGE_OPTIONS.small).toEqual({ usd: 5, calls: 125 });
    expect(RECHARGE_OPTIONS.medium).toEqual({ usd: 20, calls: 500 });
    expect(RECHARGE_OPTIONS.large).toEqual({ usd: 50, calls: 1250 });
  });
});
