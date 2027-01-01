# Katapayadi Numerology

The South Indian Sanskrit system where consonants stand for the digits 0–9. The name is the mnemonic ka-ṭa-pa-yā-ādi ("beginning with ka, ṭa, pa, ya"): each of those four letters starts a run that counts from 1. Its most famous application is codifying the 72 Melakarta ragas of Carnatic music — each raga's name encodes its scale numerically.

## The mapping (Sanskrit vargas)

| Digit | ka-group | ṭa-group | pa-group | ya-group |
|---|---|---|---|---|
| 1 | क ka | ट ṭa | प pa | य ya |
| 2 | ख kha | ठ ṭha | फ pha | र ra |
| 3 | ग ga | ड ḍa | ब ba | ल la |
| 4 | घ gha | ढ ḍha | भ bha | व va |
| 5 | ङ ṅa | ण ṇa | म ma | श śa |
| 6 | च ca | त ta | — | ष ṣa |
| 7 | छ cha | थ tha | — | स sa |
| 8 | ज ja | द da | — | ह ha |
| 9 | झ jha | ध dha | — | — |
| 0 | ञ ña | न na | — | — |

Reading rule (and the tradition's signature quirk): digits are read in **reverse order** — the *last* letter of the word contributes the *most significant* digit. A vowel attached to a consonant adds nothing; a standalone vowel counts as 0. Example: *Mecakalyani* begins ma (5), ca (6), read in reverse as 65, its melakarta number.

## Edge cases the engine handles

- **Reverse digit order** (the melakarta convention) vs. straight sum — both reported, clearly labeled.
- **Conjunct consonants** (samyoga): each component letter maps separately.
- **Cross-tradition anchor**: the resulting number is checked against the 72-raga cycle (modulo 72) and cross-referenced with the Jyotisha Nakshatra position — the two systems share South Indian astronomical roots.

## API endpoint

```json
{"endpoint": "full-profile", "fullName": "Kalyani", "birthDate": "1990-05-15"}
```

Katapayadi results appear in the `traditions.katapayadi` block with the reverse-order digits, total, and raga-cycle position.

MCP tools: `calculate_katapayadi`.
