# Chaldean Numerology

The older Babylonian system, mapping letters 1–8 by sound vibration rather than alphabet position. 9 is held sacred and never assigned to a letter. Chaldean reads the *name commonly used*, not necessarily the birth name.

## Letter values

| Value | Letters |
|---|---|
| 1 | A, I, J, Q, Y |
| 2 | B, K, R |
| 3 | C, G, L, S |
| 4 | D, M, T |
| 5 | E, H, N, X |
| 6 | U, V, W |
| 7 | O, Z |
| 8 | F, P |

## Distinguishing features

- **Compound numbers up to 52** carry their own oracle meanings before reduction, unlike Pythagorean's immediate reduction.
- **No letter maps to 9**; totals may still reduce through to 9. A hand-rolled implementation that assigns 9 to I or R is using the Pythagorean table — the classic integration error.
- **Single-digit roots 1–8** each carry a planetary ruler.
- **Name used day-to-day**: the engine accepts `currentName` for the reading name while `fullName` anchors the western profile.

## API endpoint

```json
{"endpoint": "chaldean", "fullName": "Ada Lovelace"}
```

Response shape (abridged):

```json
{
  "result": {
    "chaldean": {
      "total": 39,
      "reduced": 3,
      "master": null,
      "breakdown": [
        {"letter": "A", "value": 1}, {"letter": "d", "value": 4},
        {"letter": "a", "value": 1}
      ]
    }
  }
}
```

Per-letter `breakdown` makes every total auditable — the property hand implementations lose when they collapse to a sum.

MCP tools: `calculate_chaldean`.
