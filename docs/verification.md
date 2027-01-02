# Verification

What was checked against the live API (version 1.1.0) on 2027-01-02, and what is wrong at the moment.

**60 of 64 benchmarks pass.** The other 4 are wrong answers from the API, explained below. No SDK version is published until all pass. REST and MCP give the same answer in all 40 comparisons of `check_parity.py`.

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
| Kua number, births from 4 February on | Right, when `gender` is sent |
| Impossible dates and unknown time zones | Refused |

## Known wrong results

Do not rely on these until this page says otherwise.

| Where | What is wrong | Example | Right answer |
|---|---|---|---|
| `panchanga` | Weekday, rahu, yamaganda and gulika are one day early where the sun rises before midnight UTC: most of Asia and Australia | 2026-06-04 09:00, Bangkok: Wednesday | Thursday |
| `panchanga` | Births at night get the sun times of another day, and `hora` is `null` | 2026-03-04 22:00, Delhi: sunrise of 5 March | 4 March |
| MCP `calculate_chinese` | Kua number of births before 4 February | 1990-01-15, male: 3 | 2 |
| Name endpoints | Letters such as Ø, Æ, ß, Ł and Þ are dropped | Øystein: 11 | 8 |
| Name endpoints | A name without Latin letters gives 0 | Иван: 0 | An error |
| `gematria` | Arabic and Greek text gives 0, and so does Hebrew over MCP | σοφια: 0 | Use `calculate_abjad` or `calculate_isopsephy` |
| `ephemeris` | `distanceAu` of the Sun is always 1 | 1990-05-15: 1 | 1.011 |

## Input the API accepts but should refuse

- A missing `birthTimezone`, which is read as UTC. Both SDKs refuse it.
- Over MCP, a latitude beyond 90 degrees. Both SDKs and the REST API refuse it.

## Not checked

The transliteration conventions behind the kabbalistic, abjad, isopsephy and katapayadi tools, the basis of the Tibetan Nidana, and the Jain calculations.

## Repeat the checks

With a key in `NUMINOS_API_KEY`:

```bash
python3 benchmarks/run_eval.py
python3 benchmarks/check_parity.py
```

Without a key, `python3 benchmarks/run_eval.py --mocked` replays the recorded answers.
