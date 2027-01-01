# Mayan Calendrics (Tzolkin, Haab, Long Count)

The Maya ran three interlocking calendars; NUMINOS computes all three for any date.

## Tzolkin — the 260-day sacred round

20 day signs x 13 tones cycle in lockstep; a given combination recurs every 260 days (260 = LCM(20, 13)). Signs include Imix (Crocodile), Ik (Wind), Akbal (Night), ... through Ahau (Lord/Light). Tones 1–13 are the numbers of creation — Tone 1 (unity) through Tone 13 (ascension).

## Haab — the 365-day solar year

18 months of 20 days (Pop, Wo, Sip, Sotz, Sek, Xul, Yaxkin, Mol, Chen, Yax, Sak, Keh, Mak, Kankin, Muwan, Pax, Kayab, Kumku) plus **Wayeb** — 5 unlucky days at year's end.

## Calendar Round

Tzolkin + Haab re-synchronize every 18,980 days (52 years) — the Mesoamerican "century."

## Long Count

The linear day count from the creation date (August 11, 3114 BCE in the GMT correlation): baktun (144,000 days), katun (7,200), tun (360), uinal (20), kin (1). A date like 13.0.12.9.14 unambiguously locates any day in deep time.

## API

MCP tool `calculate_mayan`:

```json
{"name": "calculate_mayan", "arguments": {"birthDate": "1990-05-15"}}
```

Returns the Tzolkin, Haab and Long Count. REST has no endpoint for this tradition.

> **Known issue:** the Tzolkin day is wrong for every date. For 2012-12-21 the tool returns 13 Imix; the right answer is 4 Ahau. The Haab and Long Count are right. Details: [verification](../verification.md#known-wrong-results).
