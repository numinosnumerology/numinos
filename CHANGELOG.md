# Changelog

All notable changes to the NUMINOS SDKs, API, MCP server and documentation. SDK and API have separate version numbers: entries named "SDK" are releases on npm and PyPI and include the API changes since the release before; entries named "API" follow the version in the OpenAPI file.

## [Unreleased]

## [SDK 1.0.0] — 2027-01-02

### SDKs
- First release on npm and PyPI: `npm install numinos`, `pip install numinos`.
- The SDKs, MCP setups and examples use `https://www.numinosnumerology.com/api/v1` and `https://www.numinosnumerology.com/mcp`. The Supabase addresses keep working. Agent payments still use the Supabase address.
- `scripts/bump-version.py` sets the version everywhere and dates this file.
- Results are typed for all 17 endpoints, in TypeScript and Python (`py.typed`), and the types are tested against recorded live answers.
- `birthTimezone` is required for `ephemeris`, `panchanga` and `chart-d1`, and unknown zones are refused. The API refuses a missing zone too, since 2027-01-02.
- Unknown options, impossible dates and empty names are refused before a request is sent.
- Retries reuse one `Idempotency-Key`. A recharge whose answer was lost is never repeated on its own: the error carries the key to use.
- Timeouts cover the whole answer, including the body. Redirects are refused, and keys are removed from error messages.
- One error class with the status, code, request id and next step. Python errors can be pickled.
- Python: results are plain dictionaries; `numinos.response` is gone. Clients can be closed and used with `with`.
- A release is refused until every benchmark has passed against the live API.

### Changed
- `ephemeris` leaves out `distanceAu` for the Sun, where it was always 1. The field is optional in both SDKs.
- `karmic-debt` also finds debts in the Soul Urge and the Expression number, over REST and MCP. Some people without a debt before now have one: Ada Lovelace, born 1990-05-15, has 19 in the Soul Urge.
- MCP `calculate_chinese` takes `gender` for the Kua number and leaves the number out without it.
- Compact mode: the "40–52% fewer tokens" claim is replaced by measurements. REST saves 0–8%. MCP saves 29–50%, nearly all of it white space. See `docs/compact-mode.md`.
- The recharge examples buy at most one recharge per run.
- The 5 free calls are counted per account and shared across its agent keys.
- MCP tools have titles and are marked read-only, and the server speaks protocol 2025-06-18.
- The MCP Registry name is `io.github.numinosnumerology/numinos`, which needs only a GitHub sign-in to publish.
- MCP server: notifications get an empty 202, and the event-stream GET gets a 405. Standard MCP clients can now connect. Checked live on 2027-01-01.
- MCP and REST calls without a valid key return links to create a key and see prices.
- README and citation guide rewritten: statements a reader can check instead of superlatives, APA and BibTeX formats, and how to cite a single result.
- `CITATION.cff` gives the API version (1.1.0), as in the OpenAPI file.
- TypeScript 7 and Vitest 5 for development, which removes two critical advisories in the test tools. The published packages are not affected.
- The SDKs and examples are now MIT licensed. The engine, API and MCP server stay proprietary.
- Package descriptions and keywords use the terms developers search for.

### Fixed
- API and MCP, checked live on 2027-01-02: the ascendant and houses, Placidus cusps, yoga, yamaganda, the Mayan Tzolkin, runes, the dasha balance, the MCP Personal Year, and Hebrew `digitalRoot`.
- API and MCP, second round on 2027-01-02: the panchanga weekday and its periods in Asia and Australia, hora at night, the Kua number of births before 4 February, and names with Ø, Æ, ß, Ł or Þ.
- API and MCP, third round on 2027-01-02: accented letters in REST `gematria`, the letters ı, Ħ and Ŋ in names, and the sunrise and sunset of births at night.
- API and MCP refuse a missing `birthTimezone`, years that make no sense, and values of `vortex` and `compact` of the wrong type.
- API and MCP refuse names without Latin letters, and `gematria` refuses Arabic and Greek text. Both gave 0 before.
- API and MCP refuse impossible dates, unknown time zones and options, local times skipped by daylight saving, and names that mix Latin and Cyrillic letters. MCP tool errors are answers with `isError`, not HTTP errors.
- Letter and value tables for abjad, isopsephy, katapayadi and the Elder Futhark, and the Zoroastrian day names.
- Worked examples in `docs/endpoints.md`, checked against the live API. Personal Year keeps master numbers (22 in the example).
- Golden vectors with wrong expected values.
- REST `full-profile` is documented as the eleven calculations it returns. All 16 traditions come from the MCP tool `calculate_full_profile`.
- `gematria` is documented for Latin and Hebrew text only.
- Python package build, and strict type errors in the TypeScript examples.
- Examples and SDK READMEs read `lifePath.reduced`, the field the API documents.
- Claude Desktop setup, which needs the `mcp-remote` bridge.
- `server.json` and `context7.json` now match their published schemas.

### Added
- All 67 benchmarks pass against the live API on 2027-01-02, and REST and MCP agree in 40 of 40 comparisons. The answers are recorded in `benchmarks/fixtures.json`.
- `docs/build-with-agents.md`: one guide and one prompt to build an app with a coding agent.
- `examples/mock-server`: the API and MCP server on your machine, without a key. It replays recorded answers and never calculates.
- `examples/recipes`: complete files for TypeScript, Next.js, Vercel AI SDK, FastAPI, OpenAI Agents SDK and LangChain.
- Claude Code plugin, and setup for Claude Code, Codex and Gemini CLI.
- `spec/openapi.json`: one request and one answer type per endpoint, selected by `endpoint`, so generated clients know which fields to send and expect. Every recorded answer and every SDK request is tested against it.
- `codemeta.json` and `glama.json`.
- `benchmarks/check_parity.py` compares REST with MCP for the same input.
- Result schemas for every endpoint in `spec/openapi.json`.
- `docs/data-handling.md`, and benchmarks for accents, apostrophes, compact mode, year boundaries and astronomy.
- Code of conduct, and issue forms that ask for what is needed to reproduce a problem.
- `docs/get-a-key.md`, linked from every entry point.
- Secret scanning, Dependabot, package install tests, link and version checks in CI.
- `RELEASING.md` and a release workflow that publishes only when the tag matches the package versions.

### Removed
- The workflow that committed `llms-full.txt` directly to `main`. CI now fails if the file is stale.

## [API 1.1.0] — 2026-12

### Added
- HTTP 402 agentic payment protocol: autonomous recharge via `agent-pay`, balance endpoint, payment status reconciliation, auto-recharge with saved Stripe payment methods, 3D Secure support.
- Agent keys (`nag_` prefix) with prepaid balance, 5 free calls per account, $0.04/call, spending limits.
- `Idempotency-Key` header support on calculation and recharge requests.
- Compact mode: `"compact": true` for shorter field names.
- MCP server card at `/.well-known/mcp/server-card.json`.
- Knowledge graph endpoint (`/numinos-knowledge`, public).
- Vedic endpoints: `ephemeris`, `panchanga`, `chart-d1` with ayanamsa, house system, and node-type options.

### Verified
- MCP surface: 46 tools, 38 resources, 5 prompts (protocol 2025-03-26), live-verified 2027-01-01.
- All 16 traditions computed in the MCP tool `calculate_full_profile`.

## [API 1.0.0] — 2026

### Added
- 17 REST endpoints covering Western, Chaldean, Kabbalistic, Chinese, Tibetan, Jain, Jyotisha, Abjad, Isopsephy, Agrippan, Katapayadi, Zoroastrian, Vortex, and Mayan traditions plus Timing.
- MCP server (JSON-RPC 2.0) with tools, tradition resources, and guided prompts.
- Typed SDK generation from the OpenAPI 3.1 spec (TypeScript, Python, PHP, Go, C#).
