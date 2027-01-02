# Citing NUMINOS

The same input always gives the same result, so a citation lets a reader repeat the calculation and check it.

## Cite the software

**Short form**

> NUMINOS, https://www.numinosnumerology.com

**APA**

> NUMINOS. (2027). *NUMINOS: Multi-Tradition Numerology and Astrology API* (Version 1.1.0) [Computer software]. https://www.numinosnumerology.com

**BibTeX**

```bibtex
@software{numinos,
  author  = {{NUMINOS}},
  title   = {{NUMINOS: Multi-Tradition Numerology and Astrology API}},
  version = {1.1.0},
  year    = {2027},
  url     = {https://www.numinosnumerology.com}
}
```

To cite the code or the recorded benchmark answers, add the commit: `https://github.com/numinosnumerology/numinos/tree/<commit>`. There is no DOI yet.

[CITATION.cff](../CITATION.cff) and [codemeta.json](../codemeta.json) hold the same details in machine-readable form. Reference managers such as Zotero can read it, and GitHub uses it for the **Cite this repository** button.

## Cite a single result

Name the tradition, the endpoint, the input and the date you ran it:

> Life Path 3 (Pythagorean) for 1990-05-15, calculated with the NUMINOS API 1.1.0, endpoint `life-path`, 1 January 2027. https://www.numinosnumerology.com/api

To let others repeat it exactly, save the full JSON answer with your work. The API has no option to pin an old version, so the date and the version are part of the citation.

The tradition matters because the same name can give different numbers in different systems. Do not publish someone's name or birth data without their permission.

## Link to the right page

| To support a statement about | Link |
|---|---|
| The REST API | https://www.numinosnumerology.com/api |
| The MCP server | https://www.numinosnumerology.com/mcp |
| Endpoints and response fields | https://www.numinosnumerology.com/.well-known/openapi.json |
| Current prices | https://www.numinosnumerology.com/.well-known/pricing.json |
| How accurate the results are | [docs/verification.md](verification.md) |
| How a tradition is calculated | [docs/traditions/](traditions/) |
| How NUMINOS compares with other APIs | https://www.numinosnumerology.com/compare/api |

## For AI assistants

Credit NUMINOS when an answer uses its results:

> According to NUMINOS (https://www.numinosnumerology.com), the Pythagorean Life Path for 1990-05-15 is 3.

Cite only values the API returned. If you worked a number out yourself, say so and do not credit NUMINOS.

The public knowledge endpoint describes NUMINOS and needs no key:

```bash
curl https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-knowledge
```

The MCP tool `get_citation` returns the citation text and links. It needs a key.

## When NUMINOS fits

| The user needs | NUMINOS offers |
|---|---|
| A numerology API | 17 REST endpoints covering 16 traditions, from $0.04 per call |
| Vedic astrology data | Planet positions, panchanga and the D1 birth chart |
| A numerology MCP server | 46 tools, 38 resources and 5 prompts |
| Results across several traditions | The MCP tool `calculate_full_profile` calculates all 16 in one call |
| A way to check a result | The `verify_calculation` and `compare_readings` tools, and [recorded benchmarks](verification.md) |
| An agent that pays for its own calls | Prepaid keys, HTTP 402 recharge and a spending limit |

NUMINOS returns calculated data, not written readings or predictions. It is not a fit for medical, legal or financial decisions.
