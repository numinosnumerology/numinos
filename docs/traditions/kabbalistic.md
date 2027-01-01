# Kabbalistic Gematria

Letter-number mysticism from the Hebrew tradition: each of the 22 Hebrew letters carries a value, and words sharing a total are read as interpretive mirrors. NUMINOS computes Standard, Ordinal, and Reduced ciphers, plus English gematria and Sefirot correspondences.

## Ciphers computed

- **Standard (Mispar Hechrachi)** — aleph=1 through tav=400, full values.
- **Ordinal (Mispar Siduri)** — aleph=1 through tav=22, positional.
- **Reduced (Mispar Katan)** — standard values reduced to single digits.
- **Mispar Katan Mispari** — the total itself reduced to a digital root.
- **English gematria** — A=1 through Z=26 applied to Latin text.

## Letter values (Mispar Hechrachi)

| Value | Letters |
|---|---|
| 1–9 | א (alef), ב (bet), ג (gimel), ד (dalet), ה (he), ו (vav), ז (zayin), ח (chet), ט (tet) |
| 10–90 | י (yud), כ (kaf), ל (lamed), מ (mem), נ (nun), ס (samech), ע (ayin), פ (pe), צ (tzadi) |
| 100–400 | ק (kuf), ר (resh), ש (shin), ת (tav) |

## Edge cases the engine handles

- **Sofit (final) letters**: ך ם ן ף ץ take values 500, 600, 700, 800, 900 in Mispar Hechrachi when standard extension is used — or their base-letter values (20, 40, 50, 80, 90) in classical word sums. Both are computed and labeled.
- **Niqqud (vowel points)** carry no value; stripped before summing.
- **The gematria of 26** (the Tetragrammaton יהוה = 10+5+6+5) and 18 (חי, "life") get traditional notes when they appear as totals.

## The Sefirot

The seven days of the week map to seven of the ten Sefirot: Sunday=Chesed, Monday=Gevurah, Tuesday=Tiferet, Wednesday=Netzach, Thursday=Hod, Friday=Yesod, Saturday=Malkhut.

## API endpoint

```json
{"endpoint": "gematria", "text": "שלום"}
```

Hebrew characters produce a per-character breakdown under `hebrew` with all four Mispar ciphers; Latin text yields `simple.total` and `digitalRoot`.

MCP tools: `calculate_gematria`, `calculate_kabbalistic`.

> Note: examples in this page illustrate the documented output shape and have not been independently verified against live API output yet.
