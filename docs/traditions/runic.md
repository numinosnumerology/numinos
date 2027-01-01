# Runic Numerology (Elder Futhark)

The 24-rune Elder Futhark alphabet, ordered f-u-th-a-r-k, carries numerological correspondences by position (1–24) and by the three aettir (groups of eight) governing cycles of material, growth, and spirit.

## The 24 runes

| # | Rune | # | Rune | # | Rune |
|---|---|---|---|---|---|
| 1 | Fehu | 9 | Nauthiz | 17 | Ehwaz |
| 2 | Uruz | 10 | Isa | 18 | Mannaz |
| 3 | Thurisaz | 11 | Jera | 19 | Laguz |
| 4 | Ansuz | 12 | Eihwaz | 20 | Ingwaz |
| 5 | Raidho | 13 | Perthro | 21 | Dagaz |
| 6 | Kenaz | 14 | Algiz | 22 | Othala |
| 7 | Gebo | 15 | Sowilo | 23 | (wrap to Fehu cycle) |
| 8 | Wunjo | 16 | Tiwaz | 24 | (wrap to Uruz cycle) |

## Aettir (life-cycle domains)

- **First aett (Fehu–Wunjo, positions 1–8)** — material world: wealth, force, communication, joy.
- **Second aett (Hagalaz–Sowilo, 9–16)** — growth through trial: hail, need, stasis, harvest, crisis-to-clarity.
- **Third aett (Tiwaz–Othala, 17–24)** — spirit and inheritance: justice, birth, kinship, legacy.

## Edge cases the engine handles

- **Thurisaz and other digraph names**: the rune *name* is never letter-mapped — only its position value is used.
- **Numbers above 24** wrap through the cycle (25 → 1) with the completed turns noted in the result.
- **Master-number interplay**: western 11/22 are mapped to their rune positions (11 = Jera, 22 = Othala) without being reduced first.

## What the engine computes

- Rune correspondence for core numbers (position 1–24 with divinatory meaning).
- Aett placement — which life-cycle domain a personal number falls in.
- Cross-references with Western tradition numbers.

## API endpoint

```json
{"endpoint": "full-profile", "fullName": "Erik Red", "birthDate": "0950-01-01"}
```

Runic results appear in the `traditions.runic` block: rune, position, aett, and meaning per core number.

MCP tools: `calculate_runic`.
