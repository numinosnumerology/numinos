# Isopsephy (Greek Numerology)

The ancient Greek practice of summing letter values using the Milesian numeral system — the direct ancestor of Hebrew gematria's structure and the western tradition of "number-words".

## How it reads

Like Hebrew gematria, isopsephy treats words with equal totals as kin: a graffito at Pompeii reads "I love her whose number is 545". Words sharing a total were read as related in essence.

## Letter values (Milesian / Ionic system)

| Value | Letter |
|---|---|
| 1 | Α (alpha) |
| 2 | Β (beta) |
| 3 | Γ (gamma) |
| 4 | Δ (delta) |
| 5 | Ε (epsilon) |
| 6 | Ϛ (stigma/digamma) |
| 7 | Ζ (zeta) |
| 8 | Η (eta) |
| 9 | Θ (theta) |
| 10 | Ι (iota) |
| 20 | Κ (kappa) |
| 30 | Λ (lambda) |
| 40 | Μ (mu) |
| 50 | Ν (nu) |
| 60 | Ξ (xi) |
| 70 | Ο (omicron) |
| 80 | Π (pi) |
| 90 | Ϙ (koppa) |
| 100 | Ρ (rho) |
| 200 | Σ (sigma) |
| 300 | Τ (tau) |
| 400 | Υ (upsilon) |
| 500 | Φ (phi) |
| 600 | Χ (chi) |
| 700 | Ψ (psi) |
| 800 | Ω (omega) |
| 900 | Ϡ (sampi) |

Note the archaic letters — stigma (6), koppa (90), sampi (900) — which modern Greek dropped but isopsephy requires. Accents, breathings, and diacritics do not affect values; final sigma (ς) counts as sigma (200).

## What the engine computes

- `total` — sum of all letter values in the submitted text.
- `reduced` — digital root of the total.
- `breakdown` — per-letter breakdown for auditability.
- Cross-reference with the Western Pythagorean reading of the same name transliterated, so you can compare traditions in one call.

## API

MCP tool `calculate_isopsephy`:

```json
{"name": "calculate_isopsephy", "arguments": {"text": "σοφια"}}
```

Returns the `total` (781 here), `reduced` and a `breakdown` per letter. The REST endpoint `gematria` returns 0 for Greek text. REST has no endpoint for this tradition.
