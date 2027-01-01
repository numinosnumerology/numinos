# Verification

What was checked against the live API (version 1.1.0) on 2027-01-01, and what is wrong at the moment.

**40 of 53 benchmarks pass.** The other 13 are wrong answers from the API, explained below. No SDK version is published until all pass.

## What is right

| Checked | Result |
|---|---|
| Response shapes of all 17 endpoints | Match both SDKs and the OpenAPI file |
| Core numbers, Chaldean, Lo Shu, vortex, pinnacles | Match, except for the cases below |
| Planet positions, Sun to Pluto | Within 0.005° of Swiss Ephemeris |
| Midheaven, lunar nodes, Lahiri ayanamsa | Match Swiss Ephemeris |
| Daylight saving time at the birth place | Right, when `birthTimezone` is sent |
| Tithi, nakshatra, karana, sunrise, sunset | Right (sunrise within 15 seconds) |
| Mayan Long Count and Haab | Right |

## Known wrong results

Do not rely on these until this page says otherwise.

| Where | What is wrong | Example | Right answer |
|---|---|---|---|
| `ephemeris`, `chart-d1` | Ascendant is 180° off, so all houses are wrong | 1815-12-10 12:00 UTC, 51.88 N 0.42 E: Leo 132.3° | Aquarius 312.3° |
| `ephemeris`, `chart-d1` | `placidus` returns equal houses | Cusps exactly 30° apart | Unequal cusps |
| `panchanga` | Yoga is 3 or 4 places too far | 2026-03-01 noon, Delhi: Shula | Shobhana |
| `panchanga` | Yamaganda is one eighth of the day early | Sunday: 4th part | 5th part |
| `panchanga` | Weekday and periods use the UTC day | 2026-06-04 21:00, New York: Friday | Thursday |
| MCP `calculate_mayan` | Tzolkin day, every date | 2012-12-21: 13 Imix | 4 Ahau |
| MCP `calculate_chinese` | Kua number, and no gender input | 1990: 9 | 1 (male), 8 (female) |
| MCP `calculate_jyotisha` | Dasha ignores the balance at birth | 1985-12-22: first period 7 years | 2.6 years |
| MCP `calculate_runic` | T, D, E, O, "th" and "ng" | T: Thurisaz (3) | Tiwaz (17) |
| MCP `calculate_personal_year` | Differs from REST for some dates | 1990-05-15 in 2027: 4 | 22 |
| MCP `detect_karmic_debt` | Misses some debts that REST finds | 1975-04-13: none | 13 |
| Name endpoints | Letters such as Ø and Æ are dropped | Øystein: 11 | 8 |
| `gematria` | `digitalRoot` is 0 for Hebrew | שלום: 0 | 7 |

## Input the API accepts but should refuse

- Days that do not exist, such as 1990-02-31. Both SDKs refuse them.
- A missing or unknown `birthTimezone`, which is read as UTC. Both SDKs refuse it.

## Not checked

The transliteration conventions behind the kabbalistic, abjad, isopsephy and katapayadi tools, the basis of the Tibetan Nidana, and the Jain calculations.

## Repeat the checks

With a key in `NUMINOS_API_KEY`:

```bash
python3 benchmarks/run_eval.py
python3 benchmarks/check_parity.py
```

Without a key, `python3 benchmarks/run_eval.py --mocked` replays the recorded answers.
