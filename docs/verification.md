# Verification

What was checked against the live API (version 1.1.0) on 2027-01-02, and what is wrong at the moment.

**64 of 67 benchmarks pass.** The other 3 are wrong answers from the API, explained below. No SDK version is published until all pass. REST and MCP give the same answer in all 40 comparisons of `check_parity.py`.

## What is right

| Checked | Result |
|---|---|
| Response shapes of all 17 endpoints | Match both SDKs and the OpenAPI file |
| Core numbers, Chaldean, Lo Shu, vortex, pinnacles | Match, except for the cases below |
| Ascendant and Placidus cusps | Within 0.11° of Swiss Ephemeris on 30 charts, and within 0.05° for births since 1975 |
| Planet positions, Sun to Pluto | Within 0.005° of Swiss Ephemeris |
| Midheaven, lunar nodes, Lahiri ayanamsa | Match Swiss Ephemeris |
| Daylight saving time at the birth place | Right, when `birthTimezone` is sent |
| Tithi, nakshatra, yoga, karana | Right |
| Sunrise and sunset of a daytime birth | Within 15 seconds |
| Mayan Tzolkin, Haab and Long Count | Right |
| Runes, including "th" and "ng" | Right |
| Dasha balance at birth | Right. Without a birth time it assumes midnight UTC and says so |
| Kua number, including births before 4 February | Right, when `gender` is sent |
| Panchanga weekday, rahu, yamaganda, gulika and hora | Right in all 40 births tested, in 10 cities, day and night |
| Impossible dates, unknown time zones, latitudes beyond 90 degrees | Refused |
| Names without Latin letters | Refused, with advice |

## Known wrong results

Do not rely on these until this page says otherwise.

| Where | What is wrong | Example | Right answer |
|---|---|---|---|
| REST `gematria` | Accented letters are dropped. MCP is right | José: 44 | 49 |
| REST name endpoints and `gematria` | The Turkish letter ı is dropped. MCP is right | `destiny` of Yıldız: 22, a false master number | 4 |
| REST and MCP name calculations | The letters Ħ and Ŋ are dropped | `destiny` of Ħal: 4 | 3 |
| `panchanga` | `sunrise`, `sunset` and `nextSunrise` of a birth at night are those of the following day. The rest of the answer is right | 2026-03-04 22:00, Delhi: sunrise of 5 March | 4 March |

Until the accents are fixed, send `gematria` the name without them: Jose instead of José.

## Input the API accepts but should refuse

- A missing `birthTimezone`, which is read as UTC. Both SDKs refuse it.
- A `targetYear` that is not a year: text gives `null` results, and 99999 is calculated.
- `vortex` with 1.5, which becomes 1, and with negative numbers.
- `compact` with any text, such as `"yes"`, which counts as `true`.

## Not checked

The transliteration conventions behind the kabbalistic, abjad, isopsephy and katapayadi tools, the basis of the Tibetan Nidana, and the Jain calculations.

## Repeat the checks

With a key in `NUMINOS_API_KEY`:

```bash
python3 benchmarks/run_eval.py
python3 benchmarks/check_parity.py
```

Without a key, `python3 benchmarks/run_eval.py --mocked` replays the recorded answers.
