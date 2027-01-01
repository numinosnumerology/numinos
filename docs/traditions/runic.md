# Runic Numerology (Elder Futhark)

The 24-rune Elder Futhark alphabet, ordered f-u-th-a-r-k, carries numerological correspondences by position (1–24) and by the three aettir (groups of eight) governing cycles of material, growth, and spirit.

## The 24 runes

| # | Rune | # | Rune | # | Rune |
|---|---|---|---|---|---|
| 1 | Fehu | 9 | Hagalaz | 17 | Tiwaz |
| 2 | Uruz | 10 | Nauthiz | 18 | Berkano |
| 3 | Thurisaz | 11 | Isa | 19 | Ehwaz |
| 4 | Ansuz | 12 | Jera | 20 | Mannaz |
| 5 | Raidho | 13 | Eihwaz | 21 | Laguz |
| 6 | Kenaz | 14 | Perthro | 22 | Ingwaz |
| 7 | Gebo | 15 | Algiz | 23 | Dagaz |
| 8 | Wunjo | 16 | Sowilo | 24 | Othala |

## Aettir (life-cycle domains)

- **First aett (Fehu–Wunjo, positions 1–8)** — material world: wealth, force, communication, joy.
- **Second aett (Hagalaz–Sowilo, 9–16)** — growth through trial: hail, need, stasis, harvest, crisis-to-clarity.
- **Third aett (Tiwaz–Othala, 17–24)** — spirit and inheritance: justice, birth, kinship, legacy.

## Edge cases the engine handles

- **Thurisaz and other digraph names**: the rune *name* is never letter-mapped — only its position value is used.
- **Numbers above 24** wrap through the cycle (25 → 1) with the completed turns noted in the result.
- **Master-number interplay**: western 11/22 are mapped to their rune positions (11 = Isa, 22 = Ingwaz) without being reduced first.

## What the engine computes

- Rune correspondence for core numbers (position 1–24 with divinatory meaning).
- Aett placement — which life-cycle domain a personal number falls in.
- Cross-references with Western tradition numbers.

## API

MCP tool `calculate_runic`:

```json
{"name": "calculate_runic", "arguments": {"text": "Erik Red"}}
```

Returns one rune per letter with its position, and the total. REST has no endpoint for this tradition.

> **Known issue:** T, D, E and O map to the wrong runes, and "th" and "ng" are not read as one rune. Details: [verification](../verification.md#known-wrong-results).
