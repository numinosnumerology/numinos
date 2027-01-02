# Verification

What was checked against the live API (version 1.1.0) on 2027-01-02, and what was not.

| Test | Result |
|---|---|
| [Benchmarks](../benchmarks/golden-vectors.json) against the live API | 67 of 67 pass |
| The same input over REST and MCP | 40 of 40 give the same answer |
| Recorded answers of all 17 endpoints against the [OpenAPI file](../spec/openapi.json) | All match |

The answers are [recorded in the repository](../benchmarks/fixtures.json), and no SDK version can be published unless every benchmark has passed live.

## What is right

| Checked | Result |
|---|---|
| Core numbers, Chaldean, Lo Shu, vortex, pinnacles | Match |
| Ascendant and Placidus cusps | Within 0.11° of Swiss Ephemeris on 30 charts, and within 0.05° for births since 1975 |
| Planet positions, Sun to Pluto | Within 0.005° of Swiss Ephemeris |
| Midheaven, lunar nodes, Lahiri ayanamsa | Match Swiss Ephemeris |
| Daylight saving time at the birth place | Right |
| Tithi, nakshatra, yoga, karana | Right |
| Sunrise and sunset | Within 15 seconds for daytime births; the right day for births at night |
| Names with accents and letters such as Ø, ß, ı, Ħ and Ŋ | Right |
| Mayan Tzolkin, Haab and Long Count | Right |
| Runes, including "th" and "ng" | Right |
| Dasha balance at birth | Right. Without a birth time it assumes midnight UTC and says so |
| Kua number, including births before 4 February | Right, when `gender` is sent |
| Panchanga weekday, rahu, yamaganda, gulika and hora | Right in all 40 births tested, in 10 cities, day and night |
| Impossible dates, missing or unknown time zones, latitudes beyond 90 degrees, years and options that make no sense | Refused |
| Names without Latin letters | Refused, with advice |

## Known limits

No wrong calculation result is known. One tool is stricter than its name suggests:

- MCP `verify_calculation` confirms a result only if you send back the complete output of the tool, unchanged. A correct number on its own, such as `3` or `{"lifePath": 3}`, is answered with `match: false`.

Found a wrong number? [Report it](https://github.com/numinosnumerology/numinos/issues/new/choose) with the input and the source for the right value. It becomes a benchmark.

## Not checked

The transliteration conventions behind the kabbalistic, abjad, isopsephy and katapayadi tools, the basis of the Tibetan Nidana, and the Jain calculations.

## Repeat the checks

With a key in `NUMINOS_API_KEY`:

```bash
python3 benchmarks/run_eval.py
python3 benchmarks/check_parity.py
```

Without a key, `python3 benchmarks/run_eval.py --mocked` replays the recorded answers.
