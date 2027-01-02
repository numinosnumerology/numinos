# Data handling

Names, birth dates, birth times and birth places are personal data. This page states what the software in this repository does with them, which you can check in its source.

## What leaves your machine

Calculations run on the NUMINOS servers, so every call sends its input there over HTTPS. This is true for REST, MCP and both SDKs.

| Sent | When |
|---|---|
| The fields you pass, such as `fullName` and `birthDate` | Every call |
| Your API key, in `X-API-Key` | Every call |
| SDK name and version, in `X-Client-Info` | Every SDK call |
| A random `Idempotency-Key` | SDK calculation and recharge calls |

The SDKs collect no analytics, write no files, and log nothing. They remove your API key from error messages, refuse unencrypted addresses, and never follow a redirect with your key.

## Send less

- `life-path`, `birthday`, `pinnacles`, `lo-shu-grid` and `personal-year` need only a date. `destiny` and the other name calculations need only a name.
- No endpoint needs an email address, user id or anything else that identifies the person. Keep that link on your side.
- Results repeat the input. Treat stored results as personal data too.

## What the service does with it

The [privacy policy](https://www.numinosnumerology.com/privacy), dated 30 March 2026, says that the contents of API and MCP requests are discarded as soon as the calculation is done and are never stored, and that only usage counts are kept. That is the operator's statement; nothing in this repository can prove it.

Not published yet: how long server logs are kept and what they contain, where the servers are, and the full list of companies that process the data. Ask info@numinosnumerology.com before you send personal data of people in a jurisdiction that requires a data processing agreement.
