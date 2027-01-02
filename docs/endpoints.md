# Endpoint Reference

All 17 endpoints share one entry point:

```
POST https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api
X-API-Key: nmk_your_key_here
Content-Type: application/json
```

Select the calculation with the `endpoint` field in the JSON body. Results are deterministic: the same input always produces the same output. Add `"compact": true` to any request for [shorter field names](compact-mode.md).

> Checked against the live API on 2027-01-02. All 17 endpoints answer with the shapes shown here, which are also in the [OpenAPI file](../spec/openapi.json). A few values are currently wrong: see [known wrong results](verification.md#known-wrong-results) before you use a panchanga weekday in Asia or Australia, or a name with letters such as Ø.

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
    "personalYear": 22,
    "master": true,
    "universalYear": 11,
    "breakdown": {"birthMonth": 5, "birthDay": 6, "currentYear": 11}
  }
}
```

Month, day and year are reduced separately and master numbers are kept: 5 + 6 + 11 = 22.

## chaldean

Chaldean name number using the ancient Babylonian 1–8 mapping.

```json
{"endpoint": "chaldean", "fullName": "Ada Lovelace"}
```

Response shape: same `{total, reduced, master, breakdown}` structure as `destiny`, Chaldean values.

## karmic-debt

Detects karmic debt numbers (13, 14, 16, 19) in the Life Path, Birthday, Soul Urge and Expression (Destiny).

```json
{"endpoint": "karmic-debt", "birthDate": "1990-05-15", "fullName": "Ada Lovelace"}
```

```json
{
  "endpoint": "karmic-debt",
  "input": {"birthDate": "1990-05-15", "fullName": "Ada Lovelace"},
  "result": {
    "hasKarmicDebt": true,
    "debts": [{"number": 19, "source": "Soul Urge", "reducesTo": 1}],
    "lifePath": 3
  }
}
```

`source` is `Life Path`, `Birthday`, `Soul Urge` or `Expression`. The Personality number is not checked. Here the vowels a, a, o, e, a, e add up to 19.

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

Each master number has the form `{"number": 11, "source": "..."}`, where `source` names the Life Path or the Expression.

## gematria

Values for Latin text (A=1 to Z=26) and for Hebrew text.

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

Hebrew letters fill the `hebrew` object: `{"total": 376, "breakdown": [{"char": "ש", "value": 300}, ...]}` for שלום. For Hebrew text use `hebrew.total`; `digitalRoot` covers only the Latin letters.

Arabic and Greek text is refused with a 400. Use the MCP tools `calculate_abjad` and `calculate_isopsephy` for those.

> **Known issue:** accented letters are dropped, so José gives 44 instead of 49. Send Jose until this is fixed. Details: [verification](verification.md#known-wrong-results).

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

Eleven calculations in one call.

```json
{"endpoint": "full-profile", "fullName": "Ada Lovelace", "birthDate": "1815-12-10"}
```

`result` has one block per calculation, each with the same fields as the single endpoint: `lifePath`, `destiny`, `soulUrge`, `personality`, `chaldean`, `birthday`, `personalYear`, `karmicDebt`, `masterNumbers`, `loShuGrid`, `pinnacles`.

Optional: `targetYear` for the Personal Year block.

For all 16 traditions in one answer, call the MCP tool `calculate_full_profile`. It returns a `traditions` object with one block per tradition, plus `timing`.

## ephemeris

Planetary positions for a birth moment. Requires date, time, and coordinates.

```json
{
  "endpoint": "ephemeris",
  "birthDate": "1990-05-15",
  "birthTime": "14:30",
  "birthLatitude": 40.7128,
  "birthLongitude": -74.006,
  "birthTimezone": "America/New_York"
}
```

`result` contains `timestampUtc`, `location`, `ayanamsa`, `preferences`, `tropical`, `sidereal`, `nodes`, `nakshatra`, `phase`, `tithi`, `houses`, `sunTimes`, `precision` and `engineVersion`. `tropical` and `sidereal` list Sun to Pluto in this form:

```json
{"body": "Mercury", "longitude": 37.982, "latitude": -2.571, "distanceAu": 0.604, "retrograde": true, "sign": "Taurus", "signDegree": 7.982}
```

(Shortened to three decimals.) `nodes` has `mean` and `true`, each with `rahu` and `ketu`. `houses.cusps` holds 12 sidereal longitudes.

**Always send `birthTimezone`.** The API reads the birth time as UTC when the zone is missing, which moves the whole chart, and refuses unknown names. Both SDKs require it.

`placidus` does not exist inside the polar circles: the API answers 400 `placidus_undefined_polar`. The Sun has no `distanceAu`.

Options: `ayanamsaName` (`lahiri` | `raman` | `krishnamurti`, default `lahiri`), `houseSystem` (`whole_sign` | `placidus`, default `whole_sign`), `nodeType` (`mean` | `true`).

## panchanga

Vedic calendar elements for a birth moment: Vara (weekday lord), Tithi, Nakshatra, Yoga, Karana, Hora, and adverse periods.

```json
{
  "endpoint": "panchanga",
  "birthDate": "1990-05-15",
  "birthTime": "14:30",
  "birthLatitude": 40.7128,
  "birthLongitude": -74.006,
  "birthTimezone": "America/New_York"
}
```

`result` contains `vara`, `tithi`, `nakshatra`, `yoga`, `karana`, `hora`, `kaalas`, `sunrise`, `sunset`, `nextSunrise`, `dayLengthHours` and `note`. Each element has an `index` and a `name`. `tithi.index` starts at 1; the others start at 0. `kaalas` has `rahu`, `yamaganda`, `gulika` and `abhijit`, each with `start` and `end` in UTC.

Sun times, `hora` and the four periods are `null` on days when the sun does not rise or set.

`vara` starts at sunrise, so a birth at 03:00 belongs to the day before.

> **Known issue:** for births at night, `sunrise`, `sunset` and `nextSunrise` are those of the following day. Details: [verification](verification.md#known-wrong-results).

## chart-d1

Vedic D1 (Rasi) birth chart: the ascendant, each body with its sign, house, nakshatra and pada, and the dominant element and modality.

```json
{
  "endpoint": "chart-d1",
  "birthDate": "1990-05-15",
  "birthTime": "14:30",
  "birthLatitude": 40.7128,
  "birthLongitude": -74.006,
  "birthTimezone": "America/New_York"
}
```

`result` contains `available`, `ascendant`, `midheaven`, `houseSystem`, `placements`, `houseOccupancy`, `dominantElement`, `dominantModality` and `note`. A placement looks like this:

```json
{"body": "Sun", "longitude": 236.348, "sign": "Scorpio", "signDegree": 26.348, "house": 4, "retrograde": false, "nakshatra": 17, "pada": 3}
```

`nakshatra` starts at 0. `houseOccupancy` lists the bodies under the keys `"1"` to `"12"`.

---

## Validation limits

| Field | Constraint |
|---|---|
| `birthDate` | `YYYY-MM-DD`. Both SDKs also refuse days that do not exist; the API itself does not yet |
| `birthTime` | `HH:MM` or `HH:MM:SS`, 24-hour |
| `birthLatitude` | -90 to 90 |
| `birthLongitude` | -180 to 180 |
| `birthTimezone` | IANA name such as `Europe/Paris` |
| `fullName` | max 500 characters |
| `text` | max 2000 characters |
| `number` | finite, magnitude up to 1e15 |
| `targetYear` | 1 to 9999 |

Violations return HTTP 400 with an `error` message describing the constraint.

## Machine-readable spec

The OpenAPI 3.1 spec (with request examples for every endpoint family) lives at https://www.numinosnumerology.com/.well-known/openapi.json — generate typed clients with `npx openapi-generator-cli generate -i ... -g typescript-fetch`.
