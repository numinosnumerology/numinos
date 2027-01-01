/**
 * NUMINOS Numerology API — TypeScript SDK
 *
 * Zero runtime dependencies. Uses native fetch (Node 18+, Deno, Bun, browsers, edge runtimes).
 * Spec: https://www.numinosnumerology.com/.well-known/openapi.json
 *
 * Usage:
 *   import { NuminosClient } from 'numinos';
 *   const client = new NuminosClient('nmk_your_key_here');
 *   const result = await client.fullProfile({ fullName: 'John Smith', birthDate: '1990-05-15' });
 */

const DEFAULT_BASE_URL = 'https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api';

export interface NuminosConfig {
  apiKey: string;
  baseUrl?: string;
  /** Send `"compact": true` on every call for 40–52% token-optimized responses. */
  compact?: boolean;
  /** Request timeout in milliseconds. Default: 30000. */
  timeoutMs?: number;
}

export interface BirthDataInput {
  fullName: string;
  birthDate: string;
  currentName?: string;
  targetYear?: number;
  birthTime?: string;
  birthLatitude?: number;
  birthLongitude?: number;
  birthTimezone?: string;
}

export interface TextInput { text: string }
export interface NumberInput { number: number }

export type Endpoint =
  | 'life-path' | 'destiny' | 'soul-urge' | 'personality' | 'chaldean'
  | 'birthday' | 'personal-year' | 'karmic-debt' | 'master-numbers'
  | 'gematria' | 'lo-shu-grid' | 'vortex' | 'pinnacles'
  | 'full-profile' | 'ephemeris' | 'panchanga' | 'chart-d1';

/** Recharge option for the HTTP 402 agent-pay protocol. */
export type RechargeOption = 'small' | 'medium' | 'large';

/** Recharge pricing for agent keys (nag_). Human keys (nmk_) are plan-billed. */
export const RECHARGE_OPTIONS: Record<RechargeOption, { usd: number; calls: number }> = {
  small: { usd: 5, calls: 125 },
  medium: { usd: 20, calls: 500 },
  large: { usd: 50, calls: 1250 },
};

export class NuminosApiError extends Error {
  status: number;
  body: Record<string, unknown>;
  /** Machine-readable error code, e.g. `invalid_api_key`, `plan_required`, `insufficient_credits`. */
  code: string | undefined;
  /** Seconds to wait before retrying (present on HTTP 429). */
  retryAfterSeconds: number | undefined;
  /** True when the agent's prepaid balance is exhausted and a recharge is required (HTTP 402). */
  get isPaymentRequired(): boolean {
    return this.status === 402;
  }

  constructor(status: number, body: Record<string, unknown>, retryAfterSeconds?: number) {
    const msg = (body?.message as string) || (body?.error as string) || 'Unknown error';
    super(`NUMINOS API error ${status}: ${msg}`);
    this.name = 'NuminosApiError';
    this.status = status;
    this.body = body;
    this.code = body?.error as string | undefined;
    this.retryAfterSeconds = retryAfterSeconds;
  }
}

export class NuminosClient {
  private apiKey: string;
  private baseUrl: string;
  private compact: boolean;
  private timeoutMs: number;

  constructor(config: string | NuminosConfig) {
    if (typeof config === 'string') {
      if (!config) throw new Error('NuminosClient requires an API key. Get one at https://www.numinosnumerology.com/account');
      this.apiKey = config;
      this.baseUrl = DEFAULT_BASE_URL;
      this.compact = false;
      this.timeoutMs = 30000;
    } else {
      if (!config.apiKey) throw new Error('NuminosClient requires an API key. Get one at https://www.numinosnumerology.com/account');
      this.apiKey = config.apiKey;
      this.baseUrl = (config.baseUrl ?? DEFAULT_BASE_URL).replace(/\/+$/, '');
      this.compact = config.compact ?? false;
      this.timeoutMs = config.timeoutMs ?? 30000;
    }
  }

  /**
   * Raw endpoint call. Prefer the typed methods below; use this only for
   * endpoints added after this SDK version.
   */
  async call<T = Record<string, unknown>>(endpoint: Endpoint, params: Record<string, unknown> = {}): Promise<T> {
    const body: Record<string, unknown> = { endpoint, ...params };
    if (this.compact) body.compact = true;

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.timeoutMs);
    let res: Response;
    try {
      res = await fetch(this.baseUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-API-Key': this.apiKey,
        },
        body: JSON.stringify(body),
        signal: controller.signal,
      });
    } finally {
      clearTimeout(timer);
    }

    if (!res.ok) {
      const errorBody = await res.json().catch(() => ({}) as Record<string, unknown>);
      const retryAfter = res.headers.get('Retry-After');
      throw new NuminosApiError(
        res.status,
        errorBody,
        retryAfter ? Number(retryAfter) : undefined,
      );
    }

    const data = await res.json();
    return (data.result ?? data) as T;
  }

  // --- Core western numbers -------------------------------------------------

  lifePath(birthDate: string) { return this.call('life-path', { birthDate }); }
  destiny(fullName: string) { return this.call('destiny', { fullName }); }
  soulUrge(fullName: string) { return this.call('soul-urge', { fullName }); }
  personality(fullName: string) { return this.call('personality', { fullName }); }
  birthday(birthDate: string) { return this.call('birthday', { birthDate }); }
  personalYear(birthDate: string, targetYear?: number) {
    return this.call('personal-year', targetYear ? { birthDate, targetYear } : { birthDate });
  }

  // --- Combined and karmic --------------------------------------------------

  karmicDebt(birthDate: string, fullName: string) {
    return this.call('karmic-debt', { birthDate, fullName });
  }
  masterNumbers(birthDate: string, fullName: string) {
    return this.call('master-numbers', { birthDate, fullName });
  }
  pinnacles(birthDate: string) { return this.call('pinnacles', { birthDate }); }

  // --- Text-based traditions --------------------------------------------------

  chaldean(fullName: string) { return this.call('chaldean', { fullName }); }
  gematria(text: string) { return this.call('gematria', { text }); }
  loShuGrid(birthDate: string) { return this.call('lo-shu-grid', { birthDate }); }
  vortex(number: number) { return this.call('vortex', { number }); }

  // --- Composite and astrological ---------------------------------------------

  fullProfile(input: BirthDataInput) { return this.call('full-profile', { ...input }); }
  ephemeris(input: BirthDataInput) { return this.call('ephemeris', { ...input }); }
  panchanga(input: BirthDataInput) { return this.call('panchanga', { ...input }); }
  chartD1(input: BirthDataInput) { return this.call('chart-d1', { ...input }); }
}

export default NuminosClient;
