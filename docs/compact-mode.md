# Compact mode

Compact mode shortens the field names in a response, for feeding results to an LLM. The numbers are the same.

## Usage

Add `"compact": true` to any request body:

```json
{"endpoint": "full-profile", "fullName": "Ada Lovelace", "birthDate": "1815-12-10", "compact": true}
```

Works on all 17 REST endpoints and through MCP tool calls.

## What changes

Long, self-describing keys map to short ones:

| Full key | Compact key |
|---|---|
| `lifePath` | `lp` |
| `destiny` | `dy` |
| `soulUrge` | `su` |
| `personality` | `ps` |
| `reduced` | `r` |
| `master` | `m` |
| `breakdown` | `bk` |
| `total` | `t` |
| `pinnacles` | `pn` |
| `challenges` | `ch` |
| `nakshatra` | `nak` |
| `ephemeris` | `eph` |
| `panchanga` | `pan` |
| ... | ... |

Nested objects are mapped recursively; unknown keys pass through unchanged, so nothing is dropped.

## When to use it

- **MCP tool calls** — results go straight into a model's context, and compact answers are 29–50% smaller.
- **Not for humans** — dashboards and debuggers should use full mode for readability.

## Example

Full mode (Life Path):

```json
{"endpoint": "life-path", "input": {"birthDate": "1990-05-15"}, "result": {"reduced": 3, "master": false, "breakdown": {"year": 1, "month": 5, "day": 6}}}
```

Compact mode:

```json
{"endpoint": "life-path", "input": {"birthDate": "1990-05-15"}, "result": {"r": 3, "m": false, "bk": {"year": 1, "month": 5, "day": 6}}}
```

## How much it saves

Over REST, little. Measured live on 2027-01-01 (minified JSON, `o200k_base` tokenizer):

| REST endpoint | Full | Compact | Saved |
|---|---:|---:|---:|
| `full-profile` | 791 | 752 | 5% |
| `life-path` | 46 | 44 | 4% |
| All others | — | — | 0–8% |

Common words such as `reduced` are already one token, so a shorter name rarely helps.

Over MCP, more, but for another reason. Full MCP answers are indented for reading and compact ones are not, so nearly all of the saving is white space (measured on 2027-01-02):

| MCP tool | Full | Compact | Saved |
|---|---:|---:|---:|
| `calculate_full_profile` | 13,716 | 7,815 | 43% |
| `calculate_ephemeris` | 2,309 | 1,631 | 29% |
| `calculate_western` | 723 | 360 | 50% |
| `calculate_life_path` | 73 | 44 | 40% |

Use compact mode for MCP calls. For REST, parse the answer and keep only the fields you need: that saves more.

To repeat the REST measurement with your own key, run `python3 benchmarks/measure_compact.py`.

The full key map is implemented identically in the API and documented in the OpenAPI spec at https://www.numinosnumerology.com/.well-known/openapi.json.
