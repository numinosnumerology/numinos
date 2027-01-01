export type Endpoint =
  | 'life-path' | 'destiny' | 'soul-urge' | 'personality' | 'chaldean'
  | 'birthday' | 'personal-year' | 'karmic-debt' | 'master-numbers'
  | 'gematria' | 'lo-shu-grid' | 'vortex' | 'pinnacles'
  | 'full-profile' | 'ephemeris' | 'panchanga' | 'chart-d1';

// --- Inputs -----------------------------------------------------------------

export interface AstrologyOptions {
  /** IANA name such as `America/New_York`. Improves accuracy. */
  birthTimezone?: string;
  /** Default: `lahiri`. */
  ayanamsaName?: 'lahiri' | 'raman' | 'krishnamurti';
  /** Default: `whole_sign`. */
  houseSystem?: 'whole_sign' | 'placidus';
  /** Default: `mean`. */
  nodeType?: 'mean' | 'true';
}

export interface AstrologyInput extends AstrologyOptions {
  /** `YYYY-MM-DD`, Gregorian calendar. */
  birthDate: string;
  /** `HH:MM` or `HH:MM:SS`, 24-hour, local time at the birth place. */
  birthTime: string;
  birthLatitude: number;
  birthLongitude: number;
}

export interface FullProfileInput {
  fullName: string;
  /** `YYYY-MM-DD`, Gregorian calendar. */
  birthDate: string;
  /** Year for the Personal Year block. Default: the current year. */
  targetYear?: number;
}

export interface RequestOptions {
  /** Cancels the call. The promise then rejects with the signal's reason. */
  signal?: AbortSignal;
  /** Overrides the client's timeout for this call. Applies to each attempt. */
  timeoutMs?: number;
  /** Identifies one logical request. Generated for you when omitted. */
  idempotencyKey?: string;
}

// --- Results ----------------------------------------------------------------

export interface LifePathResult {
  reduced: number;
  /** True when the reduction stopped at 11, 22, 33 or 44. */
  master: boolean;
  breakdown: { year: number; month: number; day: number };
}

export interface NameResult {
  total: number;
  reduced: number;
  master: boolean;
  breakdown: { letter: string; value: number }[];
}

export interface BirthdayResult { day: number; reduced: number; master: boolean }

export interface PersonalYearResult {
  personalYear: number;
  master: boolean;
  universalYear: number;
  breakdown: { birthMonth: number; birthDay: number; currentYear: number };
}

export interface KarmicDebtResult { hasKarmicDebt: boolean; debts: number[]; lifePath: number }

export interface MasterNumbersResult { masters: number[]; lifePath: number; expression: number }

export interface GematriaResult {
  /** Null when the text has no Hebrew letters. */
  hebrew: Record<string, unknown> | null;
  simple: { total: number };
  digitalRoot: number;
}

export interface LoShuCell { number: number; count: number; present: boolean }

export interface LoShuGridResult {
  counts: Record<'1' | '2' | '3' | '4' | '5' | '6' | '7' | '8' | '9', number>;
  grid: LoShuCell[][];
}

export interface VortexResult { root: number; circuit: number[]; threeSixNine: boolean }

/** `endAge` is null for the last cycle, which has no end. */
export interface LifeCycle { number: number; startAge: number; endAge: number | null }

export interface PinnaclesResult { pinnacles: LifeCycle[]; challenges: LifeCycle[]; lifePath: number }

/**
 * The fields below are documented; the profile holds many more, so every other
 * key is `unknown` and has to be checked before use.
 */
export interface FullProfileResult {
  lifePath: LifePathResult;
  destiny: NameResult;
  soulUrge: NameResult;
  personality: NameResult;
  [key: string]: unknown;
}

/**
 * Ephemeris, panchanga and chart results. Their field names are not in the
 * OpenAPI spec yet, so the SDK does not pretend to know them.
 */
export type AstrologyResult = Record<string, unknown>;

/** Compact mode renames fields (`reduced` becomes `r`), so the full-mode types do not apply. */
export type CompactResult = Record<string, unknown>;

/** `T` in full mode, `CompactResult` when the client was created with `compact: true`. */
export type ResultOf<T, Compact extends boolean> = Compact extends true ? CompactResult : T;

// --- Agent payments -----------------------------------------------------------

/** Recharge option for the HTTP 402 agent-pay protocol. */
export type RechargeOption = 'small' | 'medium' | 'large';

/** Response fields are optional because the API marks none of them as required. */
export interface AgentBalance {
  agent_key_status?: string;
  balance_cents?: number;
  calls_remaining?: number;
  free_calls_remaining?: number;
  total_calls_available?: number;
  spending_limit_cents?: number;
  period_spent_cents?: number;
  auto_recharge?: boolean;
  auto_recharge_amount_cents?: number;
  last_recharge_at?: string | null;
  per_call_cost_cents?: number;
  recharge_options?: { id: string; cents: number; label: string; calls: number }[];
}

export interface RechargeResult {
  success: true;
  message?: string;
  amount_cents?: number;
  calls_added?: number;
  new_balance_cents?: number;
  calls_available?: number;
  receipt_url?: string;
  payment_intent_id?: string;
  limit_exceeded?: boolean;
  spending_limit_cents?: number;
  period_spent_cents?: number;
  balance_endpoint?: string;
}

export interface PaymentStatus {
  payment_intent_id?: string;
  status?: 'pending' | 'succeeded' | 'failed' | 'refunded';
  amount_cents?: number;
  service?: string;
  stripe_payment_intent_id?: string;
  receipt_url?: string;
  error_message?: string;
  created_at?: string;
}
