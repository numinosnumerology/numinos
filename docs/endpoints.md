# Endpoint Reference

All 17 endpoints share one entry point:

```
POST https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api
X-API-Key: nmk_your_key_here
Content-Type: application/json
```

Select the calculation with the `endpoint` field in the JSON body. Results are deterministic: the same input always produces the same output. Add `"compact": true` to any request for [shorter field names](compact-mode.md).

> The numbers in these examples were recalculated on 2027-01-01 from the published letter tables and the NUMINOS reference engine. They have not yet been replayed against the live API with a key; `benchmarks/run_eval.py` does that.

---

## life-path

The Life Path number — the core numerological signature of a birth date.

```json
{"endpoint": "life-path", "birthDate": "1990-05-15"}
```

```json
{
  "endpoint": "life-path",
  "input": {"birthDate": "1990-05-15"},
  "result": {
    "reduced": 3,
    "master": false,
    "breakdown": {"year": 1, "month": 5, "day": 6}
  }
}
```

`reduced` is the Life Path number; `master` is true when the reduction stopped at 11, 22, 33, or 44.

## destiny

Destiny (Expression) number from the full birth name — all letters, Pythagorean values.

```json
{"endpoint": "destiny", "fullName": "Ada Lovelace"}
```

```json
{
  "endpoint": "destiny",
  "input": {"fullName": "Ada Lovelace"},
  "result": {
    "total": 36,
    "reduced": 9,
    "master": false,
    "breakdown": [{"letter": "a", "value": 1}, {"letter": "d", "value": 4}]
  }
}
```

## soul-urge

Soul Urge (Heart's Desire) from the vowels of the name. Same request/response shape as `destiny`, vowel letters only.

## personality

Personality number from the consonants of the name. Same request/response shape as `destiny`, consonant letters only.

## birthday

Birthday number from the day of birth.

```json
{"endpoint": "birthday", "birthDate": "1990-05-15"}
```

```json
{
  "endpoint": "birthday",
  "input": {"birthDate": "1990-05-15"},
  "result": {"day": 15, "reduced": 6, "master": false}
}
```

## personal-year

Personal Year cycle for any target year (defaults to the current year).

```json
{"endpoint": "personal-year", "birthDate": "1990-05-15", "targetYear": 2027}
```

```json
{
  "endpoint": "personal-year",
  "input": {"birthDate": "1990-05-15", "targetYear": 2027},
  "result": {
    "personalYear": 4,
    "master": false,
    "universalYear": 2,
    "breakdown": {"birthMonth": 5, "birthDay": 6, "currentYear": 2}
  }
}
```

## chaldean

Chaldean name number using the ancient Babylonian 1–8 mapping.

```json
{"endpoint": "chaldean", "fullName": "Ada Lovelace"}
```

Response shape: same `{total, reduced, master, breakdown}` structure as `destiny`, Chaldean values.

## karmic-debt

Detects karmic debt numbers (13, 14, 16, 19) in the Life Path and Birthday positions.

```json
{"endpoint": "karmic-debt", "birthDate": "1990-05-15", "fullName": "Ada Lovelace"}
```

```json
{
  "endpoint": "karmic-debt",
  "input": {"birthDate": "1990-05-15", "fullName": "Ada Lovelace"},
  "result": {
    "hasKarmicDebt": false,
    "debts": [],
    "lifePath": 3
  }
}
```

## master-numbers

Scans Life Path and Expression positions for master numbers (11, 22, 33, 44).

```json
{"endpoint": "master-numbers", "birthDate": "1990-05-15", "fullName": "Ada Lovelace"}
```

```json
{
  "endpoint": "master-numbers",
  "input": {"birthDate": "1990-05-15", "fullName": "Ada Lovelace"},
  "result": {
    "masters": [],
    "lifePath": 3,
    "expression": 9
  }
}
```

## gematria

Hebrew, English, and Simple cipher values for any text.

```json
{"endpoint": "gematria", "text": "Hello World"}
```

```json
{
  "endpoint": "gematria",
  "input": {"text": "Hello World"},
  "result": {
    "hebrew": null,
    "simple": {"total": 124},
    "digitalRoot": 7
  }
}
```

Hebrew characters in the input produce a populated `hebrew` object with a per-character breakdown.

## lo-shu-grid

The 3x3 Lo Shu magic square tally from a birth date.

```json
{"endpoint": "lo-shu-grid", "birthDate": "1990-05-15"}
```

```json
{
  "endpoint": "lo-shu-grid",
  "input": {"birthDate": "1990-05-15"},
  "result": {
    "counts": {"1": 2, "2": 0, "3": 0, "4": 0, "5": 2, "6": 0, "7": 0, "8": 0, "9": 2},
    "grid": [
      [{"number": 4, "count": 0, "present": false}, {"number": 9, "count": 2, "present": true}, {"number": 2, "count": 0, "present": false}],
      [{"number": 3, "count": 0, "present": false}, {"number": 5, "count": 2, "present": true}, {"number": 7, "count": 0, "present": false}],
      [{"number": 8, "count": 0, "present": false}, {"number": 1, "count": 2, "present": true}, {"number": 6, "count": 0, "present": false}]
    ]
  }
}
```

## vortex

Vortex Mathematics digital-root circuit and Tesla 3-6-9 signature for any integer.

```json
{"endpoint": "vortex", "number": 42}
```

```json
{
  "endpoint": "vortex",
  "input": {"number": 42},
  "result": {"root": 6, "circuit": [6], "threeSixNine": true}
}
```

## pinnacles

The four Pinnacle and four Challenge cycles with age timing.

```json
{"endpoint": "pinnacles", "birthDate": "1990-05-15"}
```

```json
{
  "endpoint": "pinnacles",
  "input": {"birthDate": "1990-05-15"},
  "result": {
    "pinnacles": [
      {"number": 11, "startAge": 0, "endAge": 33},
      {"number": 7, "startAge": 34, "endAge": 42},
      {"number": 9, "startAge": 43, "endAge": 51},
      {"number": 6, "startAge": 52, "endAge": null}
    ],
    "challenges": [
      {"number": 1, "startAge": 0, "endAge": 33},
      {"number": 5, "startAge": 34, "endAge": 42},
      {"number": 4, "startAge": 43, "endAge": 51},
      {"number": 4, "startAge": 52, "endAge": null}
    ],
    "lifePath": 3
  }
}
```

## full-profile

All 16 traditions in one call — the complete 200+ calculation profile.

```json
{"endpoint": "full-profile", "fullName": "Ada Lovelace", "birthDate": "1815-12-10"}
```

Returns an object keyed by calculation: `lifePath`, `destiny`, `soulUrge`, `personality`, `birthday`, `personalYear`, `chaldean`, `karmicDebt`, `masterNumbers`, `inclusionTable`, `pinnacles`, `challenges`, `loShuGrid`, `chaldeanProfile`, `mayan`, `tibetan`, `zoroastrian`, `vortex`, `nakshatra`, and more — plus cross-tradition synthesis (`imprint`, coherence measures). Individual fields match the single-endpoint schemas above.

Optional: `targetYear` for the Personal Year block.

## ephemeris

Planetary positions for a birth moment. Requires date, time, and coordinates.

```json
{
  "endpoint": "ephemeris",
  "birthDate": "1990-05-15",
  "birthTime": "14:30",
  "birthLatitude": 40.7128,
  "birthLongitude": -74.006
}
```

Returns tropical and sidereal positions for Sun through Pluto plus nodes, with sign, degree, retrograde flag, Nakshatra placement, moon phase, and house cusps.

Options: `birthTimezone` (IANA name, improves accuracy), `ayanamsaName` (`lahiri` | `raman` | `krishnamurti`, default `lahiri`), `houseSystem` (`whole_sign` | `placidus`, default `whole_sign`), `nodeType` (`mean` | `true`).

## panchanga

Vedic calendar elements for a birth moment: Vara (weekday lord), Tithi, Nakshatra, Yoga, Karana, Hora, and adverse periods.

```json
{
  "endpoint": "panchanga",
  "birthDate": "1990-05-15",
  "birthTime": "14:30",
  "birthLatitude": 40.7128,
  "birthLongitude": -74.006
}
```

## chart-d1

Vedic D1 (Rasi) birth chart: ascendant, all nine grahas with sign/house/Nakshatra/pada, and element-modality balance.

```json
{
  "endpoint": "chart-d1",
  "birthDate": "1990-05-15",
  "birthTime": "14:30",
  "birthLatitude": 40.7128,
  "birthLongitude": -74.006
}
```

---

## Validation limits

| Field | Constraint |
|---|---|
| `birthDate` | `YYYY-MM-DD` format, enforced by regex |
| `birthTime` | `HH:MM` or `HH:MM:SS`, 24-hour |
| `birthLatitude` | -90 to 90 |
| `birthLongitude` | -180 to 180 |
| `fullName` | max 500 characters |
| `text` | max 2000 characters |
| `number` | finite, magnitude up to 1e15 |
| `targetYear` | 1 to 9999 |

Violations return HTTP 400 with an `error` message describing the constraint.

## Machine-readable spec

The OpenAPI 3.1 spec (with request examples for every endpoint family) lives at https://www.numinosnumerology.com/.well-known/openapi.json — generate typed clients with `npx openapi-generator-cli generate -i ... -g typescript-fetch`.
