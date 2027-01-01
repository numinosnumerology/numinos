# numinos (Python)

Official Python SDK for the [NUMINOS Numerology & Astrology API](https://www.numinosnumerology.com/api).

**1 runtime dependency: [`httpx`](https://www.python-httpx.org).** Sync (`NuminosClient`) and async (`AsyncNuminosClient`) clients in one package. Python 3.9+.

## Install

> **Not on PyPI yet.** Until the first release, install from GitHub:
> `pip install "numinos @ git+https://github.com/numinosnumerology/numinos#subdirectory=packages/python"`

```bash
pip install numinos
```

## Quickstart

You need an API key: [create one here](https://www.numinosnumerology.com/account). Each account includes 5 free calls, shared across all its agent keys.

```python
from numinos import NuminosClient

client = NuminosClient("nmk_your_key_here")

life_path = client.life_path("1990-05-15")
print(life_path["reduced"])  # 3
```

Async:

```python
from numinos import AsyncNuminosClient

async with AsyncNuminosClient(api_key) as client:
    profile = await client.full_profile(full_name="Ada Lovelace", birth_date="1815-12-10")
```

Every one of the 17 REST endpoints has a typed method: `life_path`, `destiny`, `soul_urge`, `personality`, `birthday`, `personal_year`, `karmic_debt`, `master_numbers`, `pinnacles`, `chaldean`, `gematria`, `lo_shu_grid`, `vortex`, `full_profile`, `ephemeris`, `panchanga`, `chart_d1`.

## Compact mode

Cut response tokens by 40-52% when feeding results to an LLM:

```python
client = NuminosClient(api_key, compact=True)
```

## Error handling

```python
from numinos import NuminosApiError

try:
    client.life_path("1990-05-15")
except NuminosApiError as e:
    print(e.status, e.code)                 # e.g. 401 invalid_api_key
    if e.is_payment_required: ...           # agent key out of credits
    if e.retry_after_seconds: ...           # HTTP 429: wait before retrying
```

## Authentication

| Key prefix | Source | Use |
|---|---|---|
| `nmk_` | [Architect plan](https://www.numinosnumerology.com/pricing) | Server-side apps |
| `nag_` | [Your account](https://www.numinosnumerology.com/account), 5 free calls per account | Autonomous agents, prepaid per-call billing |

Keys are secrets: server-side only, never in client-side code or repos.

## License

MIT. The NUMINOS API itself is a paid service and needs a key, see [pricing](https://www.numinosnumerology.com/pricing).
