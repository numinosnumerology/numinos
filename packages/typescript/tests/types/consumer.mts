// Checked by `tsc`, never run: how the built package looks to a strict TypeScript user.
import { NuminosClient, NuminosApiError, type AstrologyInput, type CompactResult, type NameResult } from 'numinos';

const client = new NuminosClient('nmk_x');
export const year: number = (await client.lifePath('1990-05-15')).breakdown.year;
export const name: NameResult = await client.destiny('Ada');
export const profile: number = (await client.fullProfile({ fullName: 'Ada', birthDate: '1815-12-10' })).lifePath.reduced;
export const own: { x: 1 } = await client.call<{ x: 1 }>('a-future-endpoint', { any: true });
await client.lifePath('1990-05-15', { signal: new AbortController().signal, timeoutMs: 5 });

const input: AstrologyInput = { birthDate: '1990-05-15', birthTime: '14:30', birthLatitude: 1, birthLongitude: 1, birthTimezone: 'UTC' };
export const ascendant: number = (await client.ephemeris(input)).houses.ascendant;
await client.ephemeris({ ...input, ayanamsaName: 'raman' });
// @ts-expect-error the time zone is required
await client.ephemeris({ birthDate: '1990-05-15', birthTime: '14:30', birthLatitude: 1, birthLongitude: 1 });
// @ts-expect-error misspelled option
await client.ephemeris({ ...input, ayanamsa: 'raman' });
// @ts-expect-error not an ayanamsa the API has
await client.ephemeris({ ...input, ayanamsaName: 'fagan' });
// @ts-expect-error not a documented field
(await client.lifePath('1990-05-15')).lifePathNumber;
// @ts-expect-error dates are strings
await client.lifePath(new Date());
// @ts-expect-error not a recharge option
await client.recharge('huge');

// Compact mode renames fields, so the full-mode types must not apply.
const compact = new NuminosClient({ apiKey: process.env.KEY!, compact: true });
export const short: CompactResult = await compact.lifePath('1990-05-15');
// @ts-expect-error `reduced` is unknown in compact mode
export const wrong: number = (await compact.lifePath('1990-05-15')).reduced;

try { await client.balance(); } catch (e) {
  if (e instanceof NuminosApiError && e.isPaymentRequired) console.log(e.helpUrl?.length, e.idempotencyKey);
}
