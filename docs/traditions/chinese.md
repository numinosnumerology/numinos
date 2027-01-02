# Chinese Numerology (Lo Shu Grid, Kua, Ba Zi)

The Chinese tradition blends the 3x3 Lo Shu magic square, the Eight Mansions Kua number, and Four Pillars (Ba Zi) element analysis.

## Lo Shu Grid

Every digit of the birth date is tallied into the 3x3 magic square:

```
4 9 2
3 5 7
8 1 6
```

Rows, columns, and diagonals each sum to 15. Missing numbers indicate absent elemental energies; repeated numbers amplify a plane (top = mental, middle = emotional/practical, bottom = physical).

### Edge cases the engine handles

- **Zero digits**: 0 contributes nothing to any cell but is recorded (a birth date like 1990-05-05 has two 0s — their absence from the grid is itself diagnostic).
- **Century years**: 19xx/20xx contribute all four digits individually (1, 9, 9, x), not the year as a number.
- **Kua formula boundaries**: years before 1900 and after 1999 use different epoch constants; the engine selects by year automatically.

## Kua number

Derived from birth year and gender; determines favorable directions and the four auspicious/inauspicious quadrants in Eight Mansions feng shui. Formula quirk: if the year-sum reduction lands on 5, males become 2 and females become 8 (5 is never a Kua number).

## Five Elements

Wood, Fire, Earth, Metal, Water — balanced across the pillars to reveal dominant and deficient elements. Each Lo Shu cell maps to an element (1 Water, 2/5/8 Earth, 3/4 Wood, 6/7 Metal, 9 Fire), so grid gaps translate directly into element deficiencies.

## API endpoint

```json
{"endpoint": "lo-shu-grid", "birthDate": "1990-05-15"}
```

Returns the `counts` per digit and the `grid`, with `present` for each cell. Missing numbers, elements, the animal year and the Kua number come from the MCP tool `calculate_chinese`, which starts the Chinese year on 4 February.

The Kua number depends on gender. Send `gender` (`male` or `female`) to get it; without it, the number is left out.

> **Known issue:** the Kua number is wrong for births before 4 February. Details: [verification](../verification.md#known-wrong-results).

MCP tools: `calculate_chinese`.
