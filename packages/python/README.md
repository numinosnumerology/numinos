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

Astrology methods need the birth place's time zone:

```python
chart = client.chart_d1(
    "1990-05-15",
    birth_time="14:30",
    birth_latitude=40.7128,
    birth_longitude=-74.006,
    birth_timezone="America/New_York",
)
```

A few results are currently wrong, such as the panchanga weekday in Asia and Australia. Read [known wrong results](https://github.com/numinosnumerology/numinos/blob/main/docs/verification.md) first.


## Typed, and the connection is reused

The package ships `py.typed`: editors complete result fields, and mypy or pyright catch a wrong name. One client keeps its connections open and can be shared between threads. Close it with `with NuminosClient(key) as client:` or `client.close()` (`aclose()` for async; create one async client per event loop).

## Compact mode

Shorter field names, for feeding results to an LLM ([how much it saves](https://github.com/numinosnumerology/numinos/blob/main/docs/compact-mode.md)). The result types then no longer apply, because `reduced` becomes `r`:

```python
client = NuminosClient(api_key, compact=True)
```

## Bad input costs nothing

Impossible dates (`1990-02-31`), wrong formats and misspelled options are refused before a call is spent, with a `NuminosValidationError` (a `ValueError`) or a `TypeError`. Names are sent exactly as you give them: the SDK never changes accents or spelling.

## Errors and retries

```python
from numinos import NuminosApiError

try:
    client.life_path("1990-05-15")
except NuminosApiError as e:
    print(e.status, e.code, e.request_id)  # e.g. 401 invalid_api_key
    if e.help_url:
        print("Fix it here:", e.help_url)  # create a key, buy a plan or add credit
```

The client retries only what cannot have been charged: failed connections, 429 and 503, up to twice and never waiting more than 30 seconds. After a timeout, dropped connection or 500, `e.outcome_unknown` is true: the call may have been billed, so the SDK leaves the decision to you (`retry_unknown_outcome=True` turns retries on). `timeout` (30 seconds) and `max_retries` (2) are set on the client.

## Agent credit

With an agent key (`nag_`) you can read the balance and buy credit. The SDK never buys on its own:

```python
client.balance()["calls_remaining"]  # free
client.recharge("small")             # charges $5 to the saved card
```

If a recharge fails with `e.outcome_unknown`, repeat it with `idempotency_key=e.idempotency_key` so you cannot pay twice. Details: [agent payments](https://github.com/numinosnumerology/numinos/blob/main/docs/agent-payments.md).

## Authentication

| Key prefix | Source | Use |
|---|---|---|
| `nmk_` | [Architect plan](https://www.numinosnumerology.com/pricing) | Server-side apps |
| `nag_` | [Your account](https://www.numinosnumerology.com/account), 5 free calls per account | Autonomous agents, prepaid per-call billing |

Keys are secrets: server-side only, never in client-side code or repos.

## License

MIT. The NUMINOS API itself is a paid service and needs a key, see [pricing](https://www.numinosnumerology.com/pricing).
