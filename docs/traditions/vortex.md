# Vortex Mathematics

Marko Rodin's discovery that the digital root of doubling sequences traces a closed circuit — and Tesla's obsession with 3, 6, 9 as the "key to the universe."

## The doubling circuit

Digital roots of powers of two: 1, 2, 4, 8, 7, 5 — then back to 1. The circuit is:

```
1 → 2 → 4 → 8 → 7 → 5 → (1)
```

Numbers 3, 6, 9 never appear in the circuit; they form the governing axis. Doubling from 3: 3, 6, 3, 6... Doubling from 9: always 9.

## Solfeggio mapping

Digital roots map to the six solfeggio frequencies:

| Root | Hz | Name |
|---|---|---|
| 1 | 396 | Liberation |
| 2 | 417 | Change |
| 3 | 528 | Transformation (Mi) |
| 4 | 639 | Connection (Fa) |
| 5 | 741 | Expression (Sol) |
| 6 | 852 | Intuition (La) |
| 9 | 963 | Unity |

## API endpoint

```json
{"endpoint": "vortex", "number": 42}
```

```json
{
  "endpoint": "vortex",
  "input": {"number": 42},
  "result": {"root": 6, "circuit": [6], "threeSixNine": true}
}
```

The `circuit` array shows the doubling path from the root; `threeSixNine` is true when the root sits on the governing axis.

MCP tools: `calculate_vortex`, `get_cosmic_clock` (live frequency of the current moment).
