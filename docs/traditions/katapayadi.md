# Katapayadi Numerology

The South Indian Sanskrit system where a word's *leading digits* determine its value: letters map to digits 1–9 by the mnemonic kā-ṭa-pa-yā-adi ("beginning with ka, ta, pa, ya"). Its most famous application is codifying the 72 Melakarta ragas of Carnatic music — each raga's name encodes its scale numerically.

## The mapping (Sanskrit vargas)

| Digit | Consonant families |
|---|---|
| 1 | क ख ग घ ङ (ka-varga); य र ल व partially |
| 2 | च छ ज झ ञ (ca-varga) |
| 3 | ट ठ ड ढ ण (ṭa-varga) |
| 4 | त थ द ध न (ta-varga) |
| 5 | प फ ब भ म (pa-varga) |
| 6 | य (ya) |
| 7 | र (ra) |
| 8 | ल (la) |
| 9 | व (va) |
| 0 | vowels and the anusvara |

Reading rule (and the tradition's signature quirk): digits are read in **reverse order** — the *last* letter of the word contributes the *most significant* digit. Vowels at word start are ignored; standalone vowels contribute 0.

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
