# Jain Numerology

Jain tradition reads numbers through the cosmology of time cycles: the Kalachakra wheel of ascending (utsarpini) and descending (avasarpini) eras. Personal numbers are interpreted against the cosmic cycle position — whether the soul's era is ascending toward knowledge or descending toward forgetting.

## Distinguishing features

- **The sacred 24**: the 24 Tirthankaras (ford-makers) make 24 the tradition's number of liberation and completion. Totals near 24 or its multiples get cycle-based readings.
- **Directional time**: the same number reads differently depending on cycle phase — a 4 in an ascending era signals steady building; in a descending era, holding ground against drift.
- **Ahimsa-compatible readings**: interpretations emphasize non-accumulation and the karma-bandha (bondage) model rather than western "power number" framing.

## What the engine computes

- Core reduced numbers from name and birth date under Jain letter-value mappings.
- Correspondence to the cosmic cycle phase and Tirthankara numbering.
- Interplay with the Timing tradition's dasha-like periods.

## API

MCP tool `calculate_jain`:

```json
{"name": "calculate_jain", "arguments": {"birthDate": "1990-05-15"}}
```

Returns the Jain values for the birth date. REST has no endpoint for this tradition.
