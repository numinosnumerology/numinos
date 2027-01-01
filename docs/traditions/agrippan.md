# Agrippan Numerology

Heinrich Cornelius Agrippa (1486–1535) fused numerology with planetary magic squares (Kamea) in *Three Books of Occult Philosophy* (Book II, chapters 4–22). Each of the seven classical planets governs a square of order n whose cells sum to planetary numerals: Saturn (3x3), Jupiter (4x4), Mars (5x5), Sun (6x6), Venus (7x7), Mercury (8x8), Moon (9x9).

## Distinguishing features

- **Planetary reduction targets**: a name reduced under Agrippa's letter table yields 1–9, and each result maps to a planet and its Kamea (1=Sun, 2=Moon, 3=Saturn... per Agrippa's Table II).
- **Magic square signatures**: each square's row/column/diagonal constant (e.g. Sun 6x6 → 111; Saturn 3x3 → 15) becomes a secondary signature number for the reading.
- **Renaissance letter values**: Agrippa's table differs from modern Pythagorean positions in specific letters — the engine applies his historical mapping, not a modernized variant.

## What the engine computes

- Name and date reductions under Agrippa's Renaissance mappings.
- The governing Kamea and planetary seal for core numbers.
- Correspondences between personal numbers and the planetary intelligence/intellect pairs of the tradition.

## API endpoint

```json
{"endpoint": "full-profile", "fullName": "Heinrich Agrippa", "birthDate": "1486-09-14"}
```

Agrippan results appear in the `traditions.agrippan` block with the governing planet, Kamea order, and seal constant.

MCP tools: `calculate_agrippan`.

> Note: examples in this page illustrate the documented output shape and have not been independently verified against live API output yet.
