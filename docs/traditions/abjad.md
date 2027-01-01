# Abjad (Arabic Numerology)

The Abjad al-Kabir ("great Abjad") system assigns values 1–1000 to the 28 Arabic letters: nine units, nine tens, nine hundreds, and 1000. Widely used across the Islamic world for name analysis and chronograms — dates encoded in phrases whose letter totals yield the year.

## Letter values (Abjad al-Kabir)

| Value | Letter |
|---|---|
| 1 | ا (alif) |
| 2 | ب (ba) |
| 3 | ج (jim) |
| 4 | د (dal) |
| 5 | ه (ha) |
| 6 | و (waw) |
| 7 | ز (zay) |
| 8 | ح (ḥa) |
| 9 | ط (ṭa) |
| 10 | ي (ya) |
| 20 | ك (kaf) |
| 30 | ل (lam) |
| 40 | م (mim) |
| 50 | ن (nun) |
| 60 | س (sin) |
| 70 | ع (ayn) |
| 80 | ف (fa) |
| 90 | ص (ṣad) |
| 100 | ق (qaf) |
| 200 | ر (ra) |
| 300 | ش (shin) |
| 400 | ت (ta) |
| 500 | ث (tha) |
| 600 | خ (kha) |
| 700 | ذ (dhal) |
| 800 | ض (ḍad) |
| 900 | ظ (ẓa) |
| 1000 | غ (ghayn) |

The sequence follows the archaic ḥabāʼī letter order (ابجد هوز حطي كلمن سعفص قرشت ثخذ ضظغ), not modern alphabet position.

## Edge cases the engine handles

- **Diacritic insensitivity**: harakat (fatha, damma, kasra, shadda) carry no value; the engine strips them before summing. A shadda'd letter counts once, not twice.
- **Hamza forms**: أ إ آ ء all resolve to alif's value (1) per classical usage.
- **No reduction in classical usage**: words are summed directly; the full total is the reading. NUMINOS also reports the digital root for cross-tradition comparison, clearly separated from the classical total.

## API

MCP tool `calculate_abjad`:

```json
{"name": "calculate_abjad", "arguments": {"text": "بسم الله"}}
```

Returns the `total` (168 here), `reduced` and a `breakdown` per letter. The REST endpoint `gematria` returns 0 for Arabic text. REST has no endpoint for this tradition.
