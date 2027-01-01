# Isopsephy (Greek Numerology)

The ancient Greek practice of summing letter values using the Milesian numeral system — the direct ancestor of Hebrew gematria's structure and the western tradition of "number-words".

## How it reads

Like Hebrew gematria, isopsephy treats words with equal totals as kin: the practice is inscribed on the Delphi temple ("know thyself" partitions into meaningful sums). Words sharing a total were read as related in essence — ancient writers built whole arguments on such equations.

## Letter values (Milesian / Ionic system)

| Value | Letters |
|---|---|
| 1 | Α (alpha), Β (beta), Γ (gamma), Δ (delta), Ε (epsilon) |
| 6 | Ϝ (stigma/digamma) |
| 7 | Ζ (zeta), Η (eta), Θ (theta) |
| 10 | Ι (iota), Κ (kappa), Λ (lambda), Μ (mu), Ν (nu) |
| 20 | Ξ (xi), Ο (omicron), Π (pi) |
| 30 | Ϙ (koppa), Ρ (rho) |
| 100 | Σ (sigma), Τ (tau), Υ (upsilon), Φ (phi) |
| 200 | Χ (chi), Ψ (psi), Ω (omega) |
| 300 | Ϡ (sampi) |

Note the archaic letters — stigma (6), koppa (90), sampi (900) — which modern Greek dropped but isopsephy requires. Accents, breathings, and diacritics do not affect values; final sigma (ς) counts as sigma (200).

## What the engine computes

- `total` — sum of all letter values in the submitted text.
- `reduced` — digital root of the total.
- `letter_values` — per-letter breakdown for auditability.
- Cross-reference with the Western Pythagorean reading of the same name transliterated, so you can compare traditions in one call.

## API endpoint

```json
{"endpoint": "gematria", "text": "σοφια"}
```

The `gematria` endpoint returns isopsephy values for Greek input alongside Hebrew and simple English gematria — the engine detects script per character.

MCP tools: `calculate_isopsephy`.
