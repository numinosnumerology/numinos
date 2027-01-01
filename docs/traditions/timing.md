# Timing Numerology

A cross-tradition layer on top of the 16 traditions: cycles within cycles that tell you *when*, not just *what*.

## Cycles computed

- **Personal Year** (1–9, or a master number): nine-year arc from new beginnings (1) through completion (9). 2027 is universal year 2+0+2+7 = 11, kept as a master number.
- **Personal Month / Personal Day**: the year cycle nested monthly and daily.
- **Universal Year/Month/Day**: the collective number everyone shares.
- **Pinnacles & Challenges**: four-phase life timeline with exact age windows.
- **Dasha-Bhukti** (from Jyotisha): Vimshottari planetary periods timed from the birth Moon's Nakshatra.
- **Mewa return** (from Tibetan): when your birth Mewa recurs in the annual cycle.
- **Obstacle years**: intersections of personal and universal cycles flagged as challenge periods.

## API endpoints

```json
{"endpoint": "personal-year", "birthDate": "1990-05-15", "targetYear": 2027}
{"endpoint": "pinnacles", "birthDate": "1990-05-15"}
```

MCP tools: `get_personal_timing`, `calculate_personal_year`, `calculate_pinnacles`.

> **Known issues:** the MCP tools reduce the birth day differently from REST, so some Personal Years differ (4 instead of 22 for the example above). The dasha periods ignore how much of the first period had passed at birth. Details: [verification](../verification.md#known-wrong-results).
