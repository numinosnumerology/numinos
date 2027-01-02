# Western (Pythagorean) Numerology

The dominant modern numerological system, assigning values 1–9 to letters based on their position in the alphabet, preserving master numbers 11, 22, 33, and 44 through reduction.

## Letter values

| Value | Letters |
|---|---|
| 1 | A, J, S |
| 2 | B, K, T |
| 3 | C, L, U |
| 4 | D, M, V |
| 5 | E, N, W |
| 6 | F, O, X |
| 7 | G, P, Y |
| 8 | H, Q, Z |
| 9 | I, R |

## Core calculations

- **Life Path** — digital root of birth year + month + day components (reduced separately, then summed). The single most important number.
- **Destiny/Expression** — sum of all letters in the full birth name.
- **Soul Urge** — vowels only; the inner desire.
- **Personality** — consonants only; the outer presentation.
- **Birthday** — the day of birth reduced (11 and 22 preserved).
- **Personal Year** — birth month + birth day + current year, reduced. Runs year-to-year, not birthday-to-birthday.
- **Pinnacles & Challenges** — four life phases derived from month/day/year, with age windows pegged to the Life Path.
- **Karmic Debt** — 13, 14, 16, 19 before the last reduction of the Life Path, Birthday, Soul Urge or Expression signal lessons carried forward.
- **Master Numbers** — 11 (intuition), 22 (master builder), 33 (master teacher), 44 (foundation) halt reduction.

## API endpoints

```json
{"endpoint": "life-path", "birthDate": "1990-05-15"}
{"endpoint": "destiny", "fullName": "Ada Lovelace"}
{"endpoint": "soul-urge", "fullName": "Ada Lovelace"}
{"endpoint": "personality", "fullName": "Ada Lovelace"}
{"endpoint": "birthday", "birthDate": "1990-05-15"}
{"endpoint": "personal-year", "birthDate": "1990-05-15", "targetYear": 2027}
{"endpoint": "karmic-debt", "birthDate": "1990-05-15", "fullName": "Ada Lovelace"}
{"endpoint": "master-numbers", "birthDate": "1990-05-15", "fullName": "Ada Lovelace"}
{"endpoint": "pinnacles", "birthDate": "1990-05-15"}
```

MCP tools: `calculate_western`, `calculate_life_path`, `calculate_destiny`, `calculate_soul_urge`, `calculate_personality`, `calculate_birthday_number`, `calculate_personal_year`, `calculate_maturity`, `calculate_bridges`, `calculate_cornerstone_capstone`, `calculate_inclusion_table`, `detect_karmic_debt`, `find_master_numbers`, `calculate_pinnacles`.
