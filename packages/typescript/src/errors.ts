/** Input rejected by the SDK before any request was sent, so it never costs a call. */
export class NuminosValidationError extends TypeError {
  /** Name of the rejected parameter, as the API spells it. */
  readonly field: string;

  constructor(field: string, message: string) {
    super(`${field}: ${message}`);
    this.name = 'NuminosValidationError';
    this.field = field;
  }
}

export interface NuminosApiErrorDetails {
  requestId?: string | undefined;
  idempotencyKey?: string | undefined;
  outcomeUnknown?: boolean;
  cause?: unknown;
}

const ACCOUNT_URL = 'https://www.numinosnumerology.com/account';
const PRICING_URL = 'https://www.numinosnumerology.com/pricing';

/** Any failed call: an HTTP error, an unusable response, a timeout or a network failure. */
export class NuminosApiError extends Error {
  /** HTTP status, or 0 when no response arrived. */
  readonly status: number;
  /** Parsed error body. Empty object when the server sent none. */
  readonly body: Record<string, unknown>;
  /**
   * Machine-readable code. From the API: `invalid_api_key`, `plan_required`, `rate_limit_exceeded`...
   * From the SDK: `network_error`, `timeout`, `invalid_response`, `unexpected_redirect`, `recharge_failed`.
   */
  readonly code: string | undefined;
  /** Seconds to wait before retrying, when the server said so. */
  readonly retryAfterSeconds: number | undefined;
  /** Server request id. Quote it when you contact support. */
  readonly requestId: string | undefined;
  /** Key sent with this request. Pass it again to repeat the same recharge without paying twice. */
  readonly idempotencyKey: string | undefined;
  /** True when the server may have processed the request (and charged for it) although it failed here. */
  readonly outcomeUnknown: boolean;

  constructor(
    status: number,
    body: Record<string, unknown> = {},
    retryAfterSeconds?: number,
    details: NuminosApiErrorDetails = {},
  ) {
    const code = typeof body.error === 'string' ? body.error : undefined;
    const message = typeof body.message === 'string' && body.message ? body.message : code;
    super(`NUMINOS API error ${status}: ${message ?? 'Unknown error'}`);
    if (details.cause !== undefined) {
      Object.defineProperty(this, 'cause', { value: details.cause, enumerable: false, configurable: true });
    }
    this.name = 'NuminosApiError';
    this.status = status;
    this.body = body;
    this.code = code;
    this.retryAfterSeconds = retryAfterSeconds;
    this.requestId = details.requestId;
    this.idempotencyKey = details.idempotencyKey;
    this.outcomeUnknown = details.outcomeUnknown ?? false;
  }

  /** True when the agent's prepaid balance is exhausted and a recharge is required (HTTP 402). */
  get isPaymentRequired(): boolean {
    return this.status === 402;
  }

  /** Page that fixes the problem: where to create a key, buy a plan or add credit. */
  get helpUrl(): string | undefined {
    if (this.status === 402) return safeUrl(this.body.payment_url) ?? ACCOUNT_URL;
    if (this.code === 'plan_required' || this.status === 429) return PRICING_URL;
    if (this.status === 401) return ACCOUNT_URL;
    return undefined;
  }
}

function safeUrl(value: unknown): string | undefined {
  return typeof value === 'string' && value.startsWith('https://') ? value : undefined;
}
