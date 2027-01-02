/**
 * NUMINOS Numerology API: TypeScript SDK
 *
 * Zero runtime dependencies. Uses native fetch (Node 18+, Deno, Bun, edge runtimes).
 * Spec: https://www.numinosnumerology.com/.well-known/openapi.json
 *
 * Usage:
 *   import { NuminosClient } from 'numinos';
 *   const client = new NuminosClient(process.env.NUMINOS_API_KEY!);
 *   const result = await client.fullProfile({ fullName: 'Ada Lovelace', birthDate: '1815-12-10' });
 */

import { NuminosApiError, NuminosValidationError } from './errors.js';
import type {
  AgentBalance, AstrologyInput, BirthdayResult, ChartD1Result, Endpoint, EphemerisResult, FullProfileInput,
  FullProfileResult, GematriaResult, KarmicDebtResult, LifePathResult, LoShuGridResult,
  MasterNumbersResult, NameResult, PanchangaResult, PaymentStatus, PersonalYearResult, PinnaclesResult,
  RechargeOption, RechargeResult, RequestOptions, ResultOf, VortexResult,
} from './types.js';
import { checkParams } from './validate.js';

export { NuminosApiError, NuminosValidationError } from './errors.js';
export type { NuminosApiErrorDetails } from './errors.js';
export type * from './types.js';

export const VERSION = '1.0.0';
export const DEFAULT_BASE_URL = 'https://www.numinosnumerology.com/api/v1';
/** Payments have their own address: the website does not forward them. */
const PAY_URL = 'https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/agent-pay';

/** Recharge pricing for agent keys (nag_). Human keys (nmk_) are plan-billed. */
export const RECHARGE_OPTIONS: Readonly<Record<RechargeOption, { usd: number; calls: number }>> = {
  small: { usd: 5, calls: 125 },
  medium: { usd: 20, calls: 500 },
  large: { usd: 50, calls: 1250 },
};

/** Longest wait the SDK does on its own. Longer waits are reported, never slept through. */
const MAX_WAIT_SECONDS = 30;
const MAX_TIMEOUT_MS = 2_147_483_647;

/** Connection failures that happen before the request leaves this machine. */
const NEVER_SENT = new Set([
  'ECONNREFUSED', 'ENOTFOUND', 'EAI_AGAIN', 'ENETUNREACH', 'EHOSTUNREACH', 'UND_ERR_CONNECT_TIMEOUT',
]);

export interface NuminosConfig<Compact extends boolean = boolean> {
  apiKey: string;
  baseUrl?: string;
  /** Send `"compact": true` on every call: shorter field names, for feeding results to an LLM. */
  compact?: Compact;
  /** Timeout of each attempt in milliseconds, including reading the response. Default: 30000. */
  timeoutMs?: number;
  /** Extra attempts after a failure that cannot have been charged. Default: 2. Use 0 to turn off. */
  maxRetries?: number;
  /**
   * Also retry when the server may already have processed the call (timeout, dropped
   * connection, HTTP 500, 502 or 504). Each attempt may then be billed. Default: false.
   */
  retryUnknownOutcome?: boolean;
}

interface Outgoing {
  method: 'GET' | 'POST';
  url: string;
  body?: string;
  idempotencyKey?: string;
  retries: number;
  /** Repeating the request can never cost anything. */
  free: boolean;
  options: RequestOptions;
}

export class NuminosClient<Compact extends boolean = false> {
  // `#` fields stay out of console.log, JSON.stringify and error reports.
  readonly #apiKey: string;
  readonly #baseUrl: string;
  readonly #compact: boolean;
  readonly #timeoutMs: number;
  readonly #maxRetries: number;
  readonly #retryUnknownOutcome: boolean;

  constructor(config: string | NuminosConfig<Compact>) {
    const c: NuminosConfig = typeof config === 'string' ? { apiKey: config } : (config ?? { apiKey: '' });
    this.#apiKey = checkKey(c.apiKey);
    this.#baseUrl = checkBaseUrl(c.baseUrl ?? DEFAULT_BASE_URL);
    this.#compact = c.compact ?? false;
    this.#timeoutMs = checkTimeout(c.timeoutMs ?? 30_000);
    this.#maxRetries = c.maxRetries ?? 2;
    if (!Number.isInteger(this.#maxRetries) || this.#maxRetries < 0 || this.#maxRetries > 10) {
      throw new NuminosValidationError('maxRetries', 'must be a whole number from 0 to 10');
    }
    this.#retryUnknownOutcome = c.retryUnknownOutcome ?? false;
  }

  /**
   * Raw call without input checks. Prefer the typed methods; use this for
   * endpoints or parameters added after this SDK version.
   */
  async call<T = Record<string, unknown>>(
    endpoint: Endpoint | (string & {}),
    params: Record<string, unknown> = {},
    options: RequestOptions = {},
  ): Promise<T> {
    const body: Record<string, unknown> = { ...params, endpoint };
    if (this.#compact) body.compact = true;
    const data = await this.#send({
      method: 'POST',
      url: this.#baseUrl,
      body: JSON.stringify(body),
      idempotencyKey: checkIdempotencyKey(options.idempotencyKey) ?? uuid(),
      retries: this.#maxRetries,
      free: false,
      options,
    });
    return (data.result ?? data) as T;
  }

  // --- Core western numbers ---------------------------------------------------

  /** Life Path number. `birthDate` is `YYYY-MM-DD`. */
  async lifePath(birthDate: string, options?: RequestOptions): Promise<ResultOf<LifePathResult, Compact>> {
    return this.call('life-path', checkParams({ birthDate }, ['birthDate']), options);
  }
  /** Destiny (Expression) number from the full birth name. */
  async destiny(fullName: string, options?: RequestOptions): Promise<ResultOf<NameResult, Compact>> {
    return this.call('destiny', checkParams({ fullName }, ['fullName']), options);
  }
  /** Soul Urge (Heart's Desire), from the vowels. */
  async soulUrge(fullName: string, options?: RequestOptions): Promise<ResultOf<NameResult, Compact>> {
    return this.call('soul-urge', checkParams({ fullName }, ['fullName']), options);
  }
  /** Personality number, from the consonants. */
  async personality(fullName: string, options?: RequestOptions): Promise<ResultOf<NameResult, Compact>> {
    return this.call('personality', checkParams({ fullName }, ['fullName']), options);
  }
  /** Birthday number, from the day of birth. */
  async birthday(birthDate: string, options?: RequestOptions): Promise<ResultOf<BirthdayResult, Compact>> {
    return this.call('birthday', checkParams({ birthDate }, ['birthDate']), options);
  }
  /** Personal Year. Without `targetYear` the server uses the current year, so results change every January. */
  async personalYear(
    birthDate: string, targetYear?: number, options?: RequestOptions,
  ): Promise<ResultOf<PersonalYearResult, Compact>> {
    return this.call('personal-year', checkParams({ birthDate, targetYear }, ['birthDate'], ['targetYear']), options);
  }

  // --- Combined and karmic ------------------------------------------------------

  async karmicDebt(
    birthDate: string, fullName: string, options?: RequestOptions,
  ): Promise<ResultOf<KarmicDebtResult, Compact>> {
    return this.call('karmic-debt', checkParams({ birthDate, fullName }, ['birthDate', 'fullName']), options);
  }
  async masterNumbers(
    birthDate: string, fullName: string, options?: RequestOptions,
  ): Promise<ResultOf<MasterNumbersResult, Compact>> {
    return this.call('master-numbers', checkParams({ birthDate, fullName }, ['birthDate', 'fullName']), options);
  }
  async pinnacles(birthDate: string, options?: RequestOptions): Promise<ResultOf<PinnaclesResult, Compact>> {
    return this.call('pinnacles', checkParams({ birthDate }, ['birthDate']), options);
  }

  // --- Text and number traditions -------------------------------------------------

  async chaldean(fullName: string, options?: RequestOptions): Promise<ResultOf<NameResult, Compact>> {
    return this.call('chaldean', checkParams({ fullName }, ['fullName']), options);
  }
  async gematria(text: string, options?: RequestOptions): Promise<ResultOf<GematriaResult, Compact>> {
    return this.call('gematria', checkParams({ text }, ['text']), options);
  }
  async loShuGrid(birthDate: string, options?: RequestOptions): Promise<ResultOf<LoShuGridResult, Compact>> {
    return this.call('lo-shu-grid', checkParams({ birthDate }, ['birthDate']), options);
  }
  async vortex(number: number, options?: RequestOptions): Promise<ResultOf<VortexResult, Compact>> {
    return this.call('vortex', checkParams({ number }, ['number']), options);
  }

  // --- Composite and astrological ---------------------------------------------------

  /** The 11 single-endpoint number results for one person, in one call. */
  async fullProfile(input: FullProfileInput, options?: RequestOptions): Promise<ResultOf<FullProfileResult, Compact>> {
    return this.call('full-profile', checkParams(input, ['fullName', 'birthDate'], ['targetYear']), options);
  }
  /** Positions of Sun to Pluto, lunar nodes, moon phase and house cusps. */
  async ephemeris(input: AstrologyInput, options?: RequestOptions): Promise<ResultOf<EphemerisResult, Compact>> {
    return this.call('ephemeris', checkParams(input, ASTROLOGY_REQUIRED, ASTROLOGY_OPTIONAL), options);
  }
  /** Vedic almanac for the moment of birth. */
  async panchanga(input: AstrologyInput, options?: RequestOptions): Promise<ResultOf<PanchangaResult, Compact>> {
    return this.call('panchanga', checkParams(input, ASTROLOGY_REQUIRED, ASTROLOGY_OPTIONAL), options);
  }
  /** Vedic birth chart (D1, rashi). */
  async chartD1(input: AstrologyInput, options?: RequestOptions): Promise<ResultOf<ChartD1Result, Compact>> {
    return this.call('chart-d1', checkParams(input, ASTROLOGY_REQUIRED, ASTROLOGY_OPTIONAL), options);
  }

  // --- Agent payments (nag_ keys) ------------------------------------------------------

  /** Credit left on this agent key. Costs nothing. */
  async balance(options: RequestOptions = {}): Promise<AgentBalance> {
    return this.#send({
      method: 'GET', url: this.#payUrl('/balance'), retries: this.#maxRetries, free: true, options,
    }) as Promise<AgentBalance>;
  }

  /**
   * Buys credit: CHARGES THE SAVED CARD. Runs only when you call it, and is never
   * retried for you. If it fails with `outcomeUnknown`, call it again with
   * `idempotencyKey: error.idempotencyKey` so a payment that did go through is not repeated.
   */
  async recharge(
    amount: RechargeOption | { amountCents: number },
    options: RequestOptions = {},
  ): Promise<RechargeResult> {
    const url = this.#payUrl('');
    let body: Record<string, unknown>;
    if (typeof amount === 'string' && Object.hasOwn(RECHARGE_OPTIONS, amount)) {
      body = { recharge_option: amount };
    } else {
      const cents = typeof amount === 'object' && amount !== null ? amount.amountCents : undefined;
      if (typeof cents !== 'number' || !Number.isSafeInteger(cents) || cents <= 0) {
        throw new NuminosValidationError('amount', "must be 'small', 'medium', 'large' or { amountCents: <whole number> }");
      }
      body = { amount_cents: cents };
    }
    const idempotencyKey = checkIdempotencyKey(options.idempotencyKey) ?? uuid();
    const data = await this.#send({
      method: 'POST', url, body: JSON.stringify(body), idempotencyKey, retries: 0, free: false, options,
    });
    if (data.success !== true) {
      throw new NuminosApiError(200, { ...data, error: 'recharge_failed' }, undefined, { idempotencyKey });
    }
    return data as unknown as RechargeResult;
  }

  /** State of an earlier recharge, by its `payment_intent_id`. Costs nothing. */
  async paymentStatus(paymentIntentId: string, options: RequestOptions = {}): Promise<PaymentStatus> {
    if (typeof paymentIntentId !== 'string' || !paymentIntentId.trim()) {
      throw new NuminosValidationError('paymentIntentId', 'must not be empty');
    }
    const url = `${this.#payUrl('/status')}?payment_intent_id=${encodeURIComponent(paymentIntentId)}`;
    return this.#send({
      method: 'GET', url, retries: this.#maxRetries, free: true, options,
    }) as Promise<PaymentStatus>;
  }

  // --- Transport ---------------------------------------------------------------------

  #payUrl(path: string): string {
    if (!this.#apiKey.startsWith('nag_')) {
      throw new NuminosValidationError('apiKey', 'agent payments need an agent key (nag_). Plan keys are billed with the plan.');
    }
    if (this.#baseUrl === DEFAULT_BASE_URL) return PAY_URL + path;
    if (!this.#baseUrl.endsWith('/numinos-api')) {
      throw new NuminosValidationError('baseUrl', 'must end in /numinos-api to find the payment endpoint');
    }
    return this.#baseUrl.replace(/numinos-api$/, 'agent-pay') + path;
  }

  async #send(request: Outgoing): Promise<Record<string, unknown>> {
    for (let attempt = 0; ; attempt++) {
      try {
        return await this.#attempt(request);
      } catch (error) {
        if (!(error instanceof NuminosApiError) || attempt >= request.retries) throw error;
        if (!this.#mayRetry(error, request.free)) throw error;
        const backoff = Math.min(0.5 * 2 ** attempt, 8) * (0.5 + Math.random() / 2);
        const wait = error.retryAfterSeconds ?? backoff;
        if (wait > MAX_WAIT_SECONDS) throw error;
        await sleep(wait * 1000, request.options.signal);
      }
    }
  }

  #mayRetry(error: NuminosApiError, free: boolean): boolean {
    if (error.status === 429 || error.status === 503) return true;
    if (!error.outcomeUnknown) return error.status === 0 && error.code === 'network_error';
    return (free || this.#retryUnknownOutcome) && error.code !== 'invalid_response';
  }

  async #attempt(request: Outgoing): Promise<Record<string, unknown>> {
    const { signal } = request.options;
    signal?.throwIfAborted();
    const timeoutMs = request.options.timeoutMs === undefined ? this.#timeoutMs : checkTimeout(request.options.timeoutMs);
    const { idempotencyKey } = request;

    const headers: Record<string, string> = { 'X-API-Key': this.#apiKey, 'X-Client-Info': `numinos-js/${VERSION}` };
    if (request.body !== undefined) headers['Content-Type'] = 'application/json';
    // The API's CORS policy does not list this header, so a browser would block the call.
    if (idempotencyKey && !isBrowser()) headers['Idempotency-Key'] = idempotencyKey;

    // One deadline for the whole attempt: a body that stalls after the headers must time out too.
    const controller = new AbortController();
    let onAbort: (() => void) | undefined;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let timedOut = false;
    const interrupted = new Promise<never>((_, reject) => {
      const stop = (reason: unknown) => { reject(reason); controller.abort(reason); };
      timer = setTimeout(() => { timedOut = true; stop(new Error(`No complete response within ${timeoutMs} ms`)); }, timeoutMs);
      onAbort = () => stop(signal!.reason);
      signal?.addEventListener('abort', onAbort, { once: true });
    });

    let response: Response;
    let raw: string;
    try {
      [response, raw] = await Promise.race([
        (async (): Promise<[Response, string]> => {
          // A redirect would hand the API key to another address, so it is never followed.
          const res = await fetch(request.url, {
            method: request.method, headers, redirect: 'manual', signal: controller.signal,
            ...(request.body === undefined ? {} : { body: request.body }),
          });
          return [res, await res.text()];
        })(),
        interrupted,
      ]);
    } catch (cause) {
      if (signal?.aborted && !timedOut) throw signal.reason;
      const message = this.#redact(describe(cause));
      const unsent = !timedOut && NEVER_SENT.has(errorCode(cause) ?? '');
      throw new NuminosApiError(0, { error: timedOut ? 'timeout' : 'network_error', message }, undefined, {
        idempotencyKey, outcomeUnknown: !unsent, cause,
      });
    } finally {
      clearTimeout(timer);
      if (onAbort) signal?.removeEventListener('abort', onAbort);
    }

    const { status } = response;
    const requestId = response.headers.get('x-request-id') ?? undefined;
    const redirected = response.type === 'opaqueredirect' || (status >= 300 && status < 400);
    if (redirected) {
      throw new NuminosApiError(status, {
        error: 'unexpected_redirect', message: 'The server tried to redirect this request. Check baseUrl.',
      }, undefined, { requestId, idempotencyKey });
    }

    raw = this.#redact(raw);
    const data = parseObject(raw);
    if (!response.ok) {
      const body = data ?? { error: 'http_error', message: raw.trim().slice(0, 500) || `HTTP ${status}` };
      throw new NuminosApiError(status, body, retryAfter(response.headers.get('Retry-After'), body), {
        requestId, idempotencyKey, outcomeUnknown: status >= 500 && status !== 503,
      });
    }
    if (!data || (typeof data.error === 'string' && data.result === undefined && data.success === undefined)) {
      throw new NuminosApiError(status, {
        ...data, error: 'invalid_response', message: 'The server answered with something other than a result.',
      }, undefined, { requestId, idempotencyKey, outcomeUnknown: true });
    }
    return data;
  }

  #redact(value: string): string {
    return value.split(this.#apiKey).join('[API key]');
  }
}

const ASTROLOGY_REQUIRED = ['birthDate', 'birthTime', 'birthLatitude', 'birthLongitude', 'birthTimezone'];
const ASTROLOGY_OPTIONAL = ['ayanamsaName', 'houseSystem', 'nodeType'];

function checkKey(value: unknown): string {
  const key = typeof value === 'string' ? value.trim() : '';
  if (!key) {
    throw new NuminosValidationError('apiKey', 'NuminosClient requires an API key. Get one at https://www.numinosnumerology.com/account');
  }
  if (!/^[\x21-\x7e]+$/.test(key)) {
    throw new NuminosValidationError('apiKey', 'contains spaces or characters that no API key has. Copy it again from your account.');
  }
  return key;
}

function checkBaseUrl(value: string): string {
  let url: URL;
  try {
    url = new URL(value);
  } catch {
    throw new NuminosValidationError('baseUrl', 'is not a valid URL');
  }
  const local = ['localhost', '127.0.0.1', '[::1]'].includes(url.hostname);
  if (url.protocol !== 'https:' && !(local && url.protocol === 'http:')) {
    throw new NuminosValidationError('baseUrl', 'must use https, otherwise the API key travels unencrypted');
  }
  if (url.username || url.password || url.search || url.hash) {
    throw new NuminosValidationError('baseUrl', 'must not contain credentials, a query or a fragment');
  }
  return value.replace(/\/+$/, '');
}

function checkTimeout(value: number): number {
  if (typeof value !== 'number' || !(value > 0) || value > MAX_TIMEOUT_MS) {
    throw new NuminosValidationError('timeoutMs', `must be between 1 and ${MAX_TIMEOUT_MS}`);
  }
  return value;
}

function checkIdempotencyKey(value: string | undefined): string | undefined {
  if (value !== undefined && (typeof value !== 'string' || !/^[\x21-\x7e]{1,255}$/.test(value))) {
    throw new NuminosValidationError('idempotencyKey', 'must be 1 to 255 visible ASCII characters');
  }
  return value;
}

function parseObject(raw: string): Record<string, unknown> | undefined {
  try {
    const value: unknown = JSON.parse(raw);
    return typeof value === 'object' && value !== null && !Array.isArray(value)
      ? (value as Record<string, unknown>) : undefined;
  } catch {
    return undefined;
  }
}

/** `Retry-After` may be seconds or an HTTP date; the API also repeats it in the body. */
function retryAfter(header: string | null, body: Record<string, unknown>): number | undefined {
  const value = header?.trim();
  if (value) {
    if (/^[0-9]+$/.test(value)) return Number(value);
    const at = Date.parse(value);
    if (!Number.isNaN(at)) return Math.max(0, Math.ceil((at - Date.now()) / 1000));
  }
  const seconds = body.retry_after_seconds;
  return typeof seconds === 'number' && seconds >= 0 ? seconds : undefined;
}

/** fetch hides the real reason of a failure in `cause`. */
function errorCode(error: unknown): string | undefined {
  const at = error as { code?: unknown; cause?: { code?: unknown } } | null;
  const code = at?.cause?.code ?? at?.code;
  return typeof code === 'string' ? code : undefined;
}

function describe(error: unknown): string {
  const text = error instanceof Error ? error.message : String(error);
  const code = errorCode(error);
  return code ? `${text} (${code})` : text;
}

function isBrowser(): boolean {
  return typeof (globalThis as { document?: unknown }).document !== 'undefined';
}

function uuid(): string {
  // Node 18 has no global crypto. This key only has to be unique, not secret.
  const c = (globalThis as { crypto?: Crypto }).crypto;
  if (typeof c?.randomUUID === 'function') return c.randomUUID();
  return 'xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx'.replace(/x/g, () => Math.floor(Math.random() * 16).toString(16));
}

function sleep(ms: number, signal?: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    signal?.throwIfAborted();
    const onAbort = () => { clearTimeout(timer); reject(signal!.reason); };
    const timer = setTimeout(() => { signal?.removeEventListener('abort', onAbort); resolve(); }, ms);
    signal?.addEventListener('abort', onAbort, { once: true });
  });
}

export default NuminosClient;
