# Timing Numerology

A cross-tradition layer on top of the 16 traditions: cycles within cycles that tell you *when*, not just *what*.

## Cycles computed

- **Personal Year** (1–9): nine-year arc from new beginnings (1) through completion (9); 2027 is universal year 2+0+2+7 = 11 → 2.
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
{"endpoint": "full-profile", "fullName": "Ada Lovelace", "birthDate": "1815-12-10", "targetYear": 2027}
```

MCP tools: `get_personal_timing`, `calculate_personal_year`, `calculate_pinnacles`.
