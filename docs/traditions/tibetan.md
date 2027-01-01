# Tibetan Kalachakra Numerology

Tibetan astrology from the Kalachakra (Wheel of Time) tantra: nine Mewa archetypes, a 60-year Rabjung cycle, five personal forces, Parkha trigrams, and the twelve Nidana links.

## The 9 Mewa

| Mewa | Color | Element |
|---|---|---|
| 1 | White | Water |
| 2 | Black | Earth |
| 3 | Blue | Water |
| 4 | Green | Wood |
| 5 | Yellow | Earth |
| 6 | White | Metal |
| 7 | Red | Fire |
| 8 | White | Earth |
| 9 | Red | Fire |

Birth-year Mewa cycles forward through the year, month, and day, giving a lifetime rhythm. Mewa assignment differs by sex (the yearly Mewa counts in opposite directions through the 3x3 grid for male and female births) — the engine applies both and labels which grid-walk produced the result.

## Rabjung cycle

A 60-year cycle (5 elements x 12 animals) beginning in 1027 CE; the current Rabjung started in 1987. Edge cases: Tibetan years begin near the February new moon, not January 1 — birth dates in January–February may belong to the previous Rabjung year, which the engine resolves from the lunar calendar. The element is *paired with gender* (male-fire vs female-fire differ).

## The Five Forces

- **La** — soul vitality
- **Sok** — life force
- **Lu** — body health
- **Wangthang** — power/charisma
- **Lungta** — wind horse (fortune)

Each fluctuates annually, computed from birth data plus current year. The five are computed as a set: traditions read Lungta (fortune) as the one to watch when it dips below the others.

## API endpoint

```json
{"endpoint": "full-profile", "fullName": "Tenzin", "birthDate": "1987-06-21"}
```

Tibetan results appear in the `traditions.tibetan` block: birth Mewa (with color/element), Rabjung year (element + animal), the five forces with current-year values, Parkha trigram, and Nidana link.

MCP tools: `calculate_tibetan`.

> Note: examples in this page illustrate the documented output shape and have not been independently verified against live API output yet.
