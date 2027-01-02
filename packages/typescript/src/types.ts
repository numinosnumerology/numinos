export type Endpoint =
  | 'life-path' | 'destiny' | 'soul-urge' | 'personality' | 'chaldean'
  | 'birthday' | 'personal-year' | 'karmic-debt' | 'master-numbers'
  | 'gematria' | 'lo-shu-grid' | 'vortex' | 'pinnacles'
  | 'full-profile' | 'ephemeris' | 'panchanga' | 'chart-d1';

// --- Inputs -----------------------------------------------------------------

export interface AstrologyOptions {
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
  /**
   * IANA name of the time zone `birthTime` is in, such as `America/New_York`.
   * Use `UTC` for a time that is already in UTC. Required, because the API
   * would otherwise read a local time as UTC and return a chart for another moment.
   */
  birthTimezone: string;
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

/** `source` is where the debt was found: Life Path, Birthday, Soul Urge or Expression. */
export interface KarmicDebtResult {
  hasKarmicDebt: boolean;
  debts: { number: number; source: string; reducesTo: number }[];
  lifePath: number;
}

/** Scans the Life Path and the Expression (Destiny) number. */
export interface MasterNumbersResult {
  masters: { number: number; source: string }[];
  lifePath: number;
  expression: number;
}

export interface GematriaResult {
  /** Null when the text has no Hebrew letters. */
  hebrew: { total: number; breakdown: { char: string; value: number }[] } | null;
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

/** Each block is the result of the single endpoint of that name. */
export interface FullProfileResult {
  lifePath: LifePathResult;
  destiny: NameResult;
  soulUrge: NameResult;
  personality: NameResult;
  chaldean: NameResult;
  birthday: BirthdayResult;
  personalYear: PersonalYearResult;
  karmicDebt: KarmicDebtResult;
  masterNumbers: MasterNumbersResult;
  loShuGrid: LoShuGridResult;
  pinnacles: PinnaclesResult;
}

// Astrology. Times are ISO 8601 in UTC, angles are degrees from 0 to 360.

export interface PlanetPosition {
  /** `Sun` to `Pluto`. */
  body: string;
  longitude: number;
  latitude: number;
  /** Distance from the Earth. The API leaves it out for the Sun. */
  distanceAu?: number;
  retrograde: boolean;
  /** `Aries` to `Pisces`. */
  sign: string;
  /** Degrees into the sign, 0 to 30. */
  signDegree: number;
}

export interface LunarNodes { rahu: number; ketu: number }

/** `index` starts at 0: 0 is Ashwini, 26 is Revati. */
export interface Nakshatra { index: number; name: string; ruler: string; deity: string; pada: number }

/** `index` starts at 1: 1 to 15 are the waxing half, 16 to 30 the waning half. */
export interface Tithi { index: number; name: string; paksha: string; fraction: number }

/** All null where the sun does not rise or set that day. */
export interface SunTimes {
  sunrise: string | null;
  sunset: string | null;
  nextSunrise: string | null;
  dayLengthHours: number | null;
}

export interface EphemerisResult {
  timestampUtc: string;
  location: { latitude: number; longitude: number };
  ayanamsa: { name: string; degrees: number; description: string };
  preferences: { ayanamsaName: string; houseSystem: string; nodeType: string };
  tropical: PlanetPosition[];
  sidereal: PlanetPosition[];
  nodes: { mean: LunarNodes; true: LunarNodes };
  nakshatra: Nakshatra & { moonLongitudeSidereal: number; moonLongitudeTropical: number };
  phase: {
    phaseName: string;
    phaseAngle: number;
    illumination: number;
    fraction: number;
    daysIntoLunation: number;
    nextNewMoon: string;
    nextFullMoon: string;
  };
  tithi: Tithi;
  /** Sidereal longitudes. `cusps` holds houses 1 to 12. */
  houses: { system: string; ascendant: number; midheaven: number; cusps: number[] };
  sunTimes: SunTimes;
  precision: string;
  engineVersion: string;
}

export interface TimeSpan { start: string; end: string }

export interface PanchangaResult extends SunTimes {
  /** `index` starts at 0, which is Sunday. */
  vara: { index: number; name: string; lord: string };
  tithi: Tithi;
  nakshatra: Nakshatra;
  /** `index` starts at 0. */
  yoga: { index: number; name: string; fraction: number };
  /** `index` starts at 0. */
  karana: { index: number; name: string };
  /** Null at night, and where the sun does not rise or set that day. */
  hora: { planetaryHour: string; hourIndex: number; isDay: boolean } | null;
  kaalas: {
    rahu: TimeSpan | null;
    yamaganda: TimeSpan | null;
    gulika: TimeSpan | null;
    abhijit: TimeSpan | null;
  };
  note: string;
}

/** Sidereal (Vedic) chart. */
export interface ChartD1Result {
  available: boolean;
  ascendant: { longitude: number; sign: string; element: string; modality: string; lord: string };
  midheaven: { longitude: number; sign: string };
  houseSystem: string;
  placements: {
    body: string;
    longitude: number;
    sign: string;
    signDegree: number;
    /** 1 to 12. */
    house: number;
    retrograde: boolean;
    /** Starts at 0, as in `Nakshatra.index`. */
    nakshatra: number;
    pada: number;
  }[];
  /** The bodies in each house, under the keys `"1"` to `"12"`. */
  houseOccupancy: Record<string, string[]>;
  dominantElement: string;
  dominantModality: string;
  note: string;
}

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
