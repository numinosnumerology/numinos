# Jyotisha (Vedic Numerology and Astrology)

The Vedic tradition contributes both numerology and the astronomical backbone of the platform: 27 Nakshatra lunar mansions, Dasha planetary periods, and the full Panchanga.

## The 27 Nakshatras

Each Nakshatra spans 13°20' of the ecliptic and carries a planetary ruler and presiding deity:

| # | Nakshatra | Ruler | Deity |
|---|---|---|---|
| 1 | Ashwini | Ketu | Ashwini Kumaras |
| 2 | Bharani | Venus | Yama |
| 3 | Krittika | Sun | Agni |
| 4 | Rohini | Moon | Brahma |
| 5 | Mrigashira | Mars | Soma |
| ... | ... | ... | ... |
| 27 | Revati | Mercury | Pushan |

(Full table returned by every Nakshatra-bearing endpoint, including degrees and pada.)

## Vimshottari Dasha

Planetary periods timed from the Moon's Nakshatra at birth: a 120-year cycle through Ketu (7y), Venus (20y), Sun (6y), Moon (10y), Mars (7y), Rahu (18y), Jupiter (16y), Saturn (19y), Mercury (17y). Sub-periods (Bhukti) nest inside.

## Panchanga

Five limbs of the Vedic day: **Vara** (weekday lord), **Tithi** (lunar day, 30 per month), **Nakshatra** (Moon's mansion), **Yoga** (Sun+Moon angular combination, 27), **Karana** (half-tithi, 11 names).

## API endpoints

```json
{"endpoint": "ephemeris", "birthDate": "1990-05-15", "birthTime": "14:30", "birthLatitude": 40.7128, "birthLongitude": -74.006, "birthTimezone": "America/New_York"}
{"endpoint": "panchanga", "birthDate": "1990-05-15", "birthTime": "14:30", "birthLatitude": 40.7128, "birthLongitude": -74.006, "birthTimezone": "America/New_York"}
{"endpoint": "chart-d1", "birthDate": "1990-05-15", "birthTime": "14:30", "birthLatitude": 40.7128, "birthLongitude": -74.006, "birthTimezone": "America/New_York"}
```

Options: `ayanamsaName` (`lahiri` | `raman` | `krishnamurti`), `houseSystem` (`whole_sign` | `placidus`), `nodeType` (`mean` | `true`).

MCP tools: `calculate_jyotisha`, `calculate_ephemeris`, `calculate_panchanga`, `calculate_chart_d1`.

Always send `birthTimezone`: without it the time is read as UTC.

The first dasha period is shortened by the part of the nakshatra the Moon had already crossed at birth. `calculate_jyotisha` takes no birth time and assumes midnight UTC, which it says in `dashaNote`.

> **Known issue:** in most of Asia and Australia, the weekday of the panchanga and the periods that depend on it are those of the day before. Details: [verification](../verification.md#known-wrong-results).
