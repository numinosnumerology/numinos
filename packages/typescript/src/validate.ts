import { NuminosValidationError } from './errors.js';

// Only inputs the API documents as invalid, or that cannot mean anything, are
// rejected here. Each of these would otherwise waste a call or, worse, return a
// confident result for the wrong input.

type Check = (field: string, value: unknown) => void;

const fail = (field: string, message: string): never => {
  throw new NuminosValidationError(field, message);
};

const text = (max: number): Check => (field, value) => {
  if (typeof value !== 'string') return fail(field, 'must be a string');
  if (!value.trim()) fail(field, 'must not be empty');
  // Code points, not UTF-16 units: never stricter than the server.
  const characters = [...value];
  if (characters.length > max) fail(field, `must be at most ${max} characters`);
  if (characters.some((c) => c.length === 1 && c >= '\uD800' && c <= '\uDFFF')) {
    fail(field, 'contains a broken Unicode character (unpaired surrogate)');
  }
};

const range = (min: number, max: number, integer = false): Check => (field, value) => {
  if (typeof value !== 'number' || !Number.isFinite(value)) return fail(field, 'must be a finite number');
  if (integer && !Number.isInteger(value)) fail(field, 'must be a whole number');
  if (value < min || value > max) fail(field, `must be between ${min} and ${max}`);
};

const oneOf = (...allowed: string[]): Check => (field, value) => {
  if (!allowed.includes(value as string)) fail(field, `must be one of ${allowed.join(', ')}`);
};

const date: Check = (field, value) => {
  const match = typeof value === 'string' ? /^([0-9]{4})-([0-9]{2})-([0-9]{2})$/.exec(value) : null;
  if (!match) return fail(field, 'must be a string in YYYY-MM-DD format');
  const [year, month, day] = [Number(match[1]), Number(match[2]), Number(match[3])];
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1];
  if (year < 1 || days === undefined || day < 1 || day > days) {
    fail(field, 'is not a real date in the Gregorian calendar');
  }
};

const time: Check = (field, value) => {
  if (typeof value !== 'string' || !/^([01][0-9]|2[0-3]):[0-5][0-9](:[0-5][0-9])?$/.test(value)) {
    fail(field, 'must be a string in 24-hour HH:MM or HH:MM:SS format');
  }
};

const timezone: Check = (field, value) => {
  if (typeof value !== 'string' || !/^[A-Za-z][A-Za-z0-9_+\-/]*$/.test(value)) {
    return fail(field, 'must be an IANA name such as America/New_York, not an offset');
  }
  try {
    new Intl.DateTimeFormat('en', { timeZone: value });
  } catch {
    // The API refuses it too; this saves the request.
    fail(field, 'is not a known time zone. Use an IANA name such as America/New_York');
  }
};

const CHECKS: Record<string, Check> = {
  birthDate: date,
  birthTime: time,
  birthLatitude: range(-90, 90),
  birthLongitude: range(-180, 180),
  birthTimezone: timezone,
  ayanamsaName: oneOf('lahiri', 'raman', 'krishnamurti'),
  houseSystem: oneOf('whole_sign', 'placidus'),
  nodeType: oneOf('mean', 'true'),
  fullName: text(500),
  text: text(2000),
  number: range(-1e15, 1e15, true),
  targetYear: range(1, 9999, true),
};

/**
 * Returns the parameters to send. Unknown names are refused because the API
 * ignores them: `ayanamsa: 'raman'` would silently return a Lahiri chart.
 */
export function checkParams(
  input: object,
  required: readonly string[],
  optional: readonly string[] = [],
): Record<string, unknown> {
  if (input === null || typeof input !== 'object') fail('input', 'must be an object');
  const params: Record<string, unknown> = {};
  for (const [name, value] of Object.entries(input)) {
    if (!required.includes(name) && !optional.includes(name)) {
      fail(name, `unknown parameter. Accepted: ${[...required, ...optional].join(', ')}`);
    }
    if (value !== undefined && !(value === null && required.includes(name))) {
      CHECKS[name]!(name, value);
      params[name] = value;
    }
  }
  for (const name of required) if (!(name in params)) fail(name, 'is required');
  return params;
}
