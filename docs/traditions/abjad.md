# Abjad (Arabic Numerology)

The Abjad al-Kabir ("great Abjad") system assigns values 1–1000 to the 28 Arabic letters in groups of nine. Widely used across the Islamic world for name analysis and chronograms — dates encoded in phrases whose letter totals yield the year.

## Letter values (Abjad al-Kabir)

| Value | Letters |
|---|---|
| 1 | ا (alif) |
| 2 | ب (ba) |
| 3 | ج (jim) |
| 4 | د (dal) |
| 5 | ه (ha) |
| 6 | و (waw) |
| 7 | ز (zay) |
| 8 | ح (ha) |
| 9 | ط (ta) |
| 10 | ي (ya) |
| 20 | ك (kaf), ل (lam) |
| 30 | م (mim), ن (nun) |
| 40 | س (sin), ع (ayn) |
| 50 | ف (fa), ص (sad) |
| 60 | ق (qad), ر (ra) |
| 70 | ش (shin), ت (ta) |
| 80 | ث (tha), خ (kha) |
| 90 | ذ (dhal), ض (dad) |
| 100 | ظ (zha), غ (ghayn) ... up to 1000 |

The sequence follows the archaic ḥabāʼī letter order (ابجد هوز حطي كلمن سعفص قرشت ثخذ ظغ), not modern alphabet position.

## Edge cases the engine handles

- **Diacritic insensitivity**: harakat (fatha, damma, kasra, shadda) carry no value; the engine strips them before summing. A shadda'd letter counts once, not twice.
- **Hamza forms**: أ إ آ ء all resolve to alif's value (1) per classical usage.
- **No reduction in classical usage**: words are summed directly; the full total is the reading. NUMINOS also reports the digital root for cross-tradition comparison, clearly separated from the classical total.

## API endpoint

```json
{"endpoint": "gematria", "text": "بسم الله"}
```

The `gematria` endpoint detects Arabic script and applies Abjad values automatically; results include the classical total, per-letter breakdown, and digital root.

MCP tools: `calculate_abjad`.
